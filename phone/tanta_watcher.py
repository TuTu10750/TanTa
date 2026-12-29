#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tanta phone-side watcher (Termux, inside Andarium Android VM)
- finds Tanta appapi local port
- polls Tokyo pool /cmd
- calls Tanta appapi, posts room lists / pull URLs
"""
import base64
import hashlib
import hmac
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HOME = Path.home() / "tanta_watcher"
CONFIG = HOME / "config.json"
LOG = HOME / "watcher.log"

DEFAULT = {
    "server": "http://18.180.69.110:18088",
    "pool_token": "",
    "uid": "",
    "token": "",
    "app_version": "3.9.2.5",
    "hmac_key": "jtn8ZdciaS4hcp3m",
    "autofollow": False,
    "max_pages": 3,
    "app_package": "bmcbik.fxhfwv.dqksfnd",
    "app_activity": "com.yunbao.phonelive.activity.LauncherActivity",
}


def load_cfg():
    cfg = dict(DEFAULT)
    try:
        cfg.update(json.loads(CONFIG.read_text(encoding="utf-8")))
    except Exception as e:
        log("config error: %s" % e)
    return cfg


CFG = load_cfg()


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + str(msg)
    try:
        HOME.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass
    print(line, flush=True)


def sign_params(params):
    ts = str(int(time.time()))
    p = dict(params)
    p["timestamp"] = ts
    msg = "".join(p[k] for k in sorted(p))
    sign = hmac.new(CFG["hmac_key"].encode(), msg.encode(), hashlib.sha256).hexdigest()
    return ts, sign


def http_json(method, url, body=None, headers=None, timeout=12):
    data = None
    h = {"User-Agent": "TantaWatcher/1.0"}
    if headers:
        h.update(headers)
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
        if not raw:
            return None
        return json.loads(raw.decode("utf-8"))


def pool_get(path, timeout=12):
    return http_json("GET", CFG["server"].rstrip("/") + path, headers={"X-Pool-Token": CFG["pool_token"]}, timeout=timeout)


def pool_post(path, body, timeout=20):
    return http_json("POST", CFG["server"].rstrip("/") + path, body=body, headers={"X-Pool-Token": CFG["pool_token"]}, timeout=timeout)


def tanta_uid():
    pkg = str(CFG.get("app_package") or "bmcbik.fxhfwv.dqksfnd")
    for su in ("/product/bin/su", "/debug_ramdisk/magisk", "su"):
        try:
            env = {"PATH": "/system/bin:/product/bin:/debug_ramdisk", "HOME": "/root"}
            p = subprocess.run([su, "-c", "stat -c %u /data/data/" + pkg],
                               capture_output=True, text=True, timeout=6, env=env)
            if p.returncode == 0 and p.stdout.strip().isdigit():
                return p.stdout.strip()
        except Exception:
            continue
    return "10132"


def candidate_ports():
    ports = []
    data = ""
    uid = tanta_uid()
    log("tanta uid = %s" % uid)
    for su in ("/product/bin/su", "/debug_ramdisk/magisk", "su"):
        try:
            env = {"PATH": "/system/bin:/product/bin:/debug_ramdisk", "HOME": "/root"}
            p = subprocess.run([su, "-c", "cat /proc/net/tcp /proc/net/tcp6"],
                               capture_output=True, text=True, timeout=8, env=env)
            if p.returncode == 0 and p.stdout:
                data = p.stdout
                log("proc net read via %s" % su)
                break
        except Exception as e:
            log("root proc read %s: %s" % (su, e))
    if not data:
        for path in ("/proc/net/tcp", "/proc/net/tcp6"):
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    data += f.read() + "\n"
            except Exception as e:
                log("read %s error: %s" % (path, e))
    for line in data.splitlines():
        parts = line.split()
        if len(parts) < 10:
            continue
        local, st, owner = parts[1], parts[3], parts[7]
        if st != "0A" or ":" not in local:
            continue
        if owner != uid:
            continue
        addr, p = local.rsplit(":", 1)
        if addr not in ("0100007F", "0000000000000000FFFF00000100007F"):
            continue
        try:
            port = int(p, 16)
        except Exception:
            continue
        if port > 0 and port not in ports:
            ports.append(port)
    if not ports:
        # fallback: ss / netstat if present
        for cmd in (["/system/bin/ss", "-ltn"], ["ss", "-ltn"], ["/system/bin/netstat", "-ltn"], ["netstat", "-ltn"]):
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
                if p.returncode != 0:
                    continue
                for m in re.finditer(r"127\.0\.0\.1:(\d+)", p.stdout):
                    port = int(m.group(1))
                    if port not in ports:
                        ports.append(port)
                if ports:
                    log("ports via %s" % " ".join(cmd))
                    break
            except Exception:
                continue
    return ports


def appapi_request(port, service, extra=None, timeout=10):
    params = {"language": "zh-cn", "service": service, "token": CFG["token"], "uid": CFG["uid"]}
    if extra:
        for k, v in extra.items():
            params[k] = str(v)
    ts, sign = sign_params(params)
    url = "http://127.0.0.1:%d/appapi/?%s&signplus=%s" % (port, urllib.parse.urlencode(params), sign)
    # Termux 普通 app UID 连探他本地 netshield 会被 reset/timeout；改以 shell UID(2000) 调系统 curl
    shell_cmd = ("curl -sS -m %d -H 'timestamp: %s' -H 'X-App-Version: %s' "
                 "-H 'X-App-Source: android' -H 'User-Agent: Dalvik/2.1.0 (Linux; U; Android 17; Andarium)' '%s'") % (
        timeout, ts, CFG["app_version"], url)
    try:
        p = subprocess.run(
            ["/product/bin/su", "2000", "-c", shell_cmd],
            env={"PATH": "/system/bin:/product/bin:/debug_ramdisk", "HOME": "/root"},
            capture_output=True, text=True, timeout=timeout + 4)
        if p.returncode == 0 and p.stdout.strip():
            return decrypt(p.stdout.strip())
        log("su2000 port %d rc=%s err=%s" % (port, p.returncode, p.stderr[:120]))
    except Exception as e:
        log("su2000 port %d err=%s" % (port, e))
    # 兜底原方式
    req = urllib.request.Request(url, headers={
        "timestamp": ts,
        "X-App-Version": CFG["app_version"],
        "X-App-Source": "android",
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 17; Andarium)",
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().strip()
    if not raw:
        return None
    return decrypt(raw)


def decrypt(raw):
    # AES-128-CBC, key = iv = jtn8ZdciaS4hcp3m
    key = CFG["hmac_key"].encode()
    kh = key.hex()
    p = subprocess.run(
        ["openssl", "enc", "-d", "-aes-128-cbc", "-a", "-A", "-K", kh, "-iv", kh],
        input=raw, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10
    )
    if p.returncode != 0:
        raise RuntimeError("decrypt failed: " + p.stderr.decode("utf-8", "replace")[:120])
    return json.loads(p.stdout.decode("utf-8"))


def start_tanta():
    pkg = str(CFG.get("app_package") or "")
    act = str(CFG.get("app_activity") or "")
    if not pkg or not act:
        return
    try:
        subprocess.run(["/system/bin/am", "start", "-n", pkg + "/" + act], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8)
        log("launch tanta requested")
    except Exception as e:
        log("launch tanta err: %s" % e)


def discover_port():
    ports = candidate_ports()
    log("candidate ports: %s" % ports)
    for p in ports:
        try:
            d = appapi_request(p, "Home.getConfig", timeout=4)
            log("port %d -> %s" % (p, str(d)[:160]))
            if d and isinstance(d, dict) and d.get("ret") == 200:
                log("appapi port = %d" % p)
                return p
        except Exception as e:
            log("port %d err: %s" % (p, e))
    return None


def room_brief(x):
    uid = str(x.get("uid") or x.get("id") or "")
    stream = str(x.get("stream") or "")
    if not uid or not stream:
        return None
    return {
        "slot": uid,
        "uid": uid,
        "stream": stream,
        "room_id": str(x.get("room_id") or ""),
        "title": str(x.get("title") or ""),
        "nickname": str(x.get("user_nickname") or x.get("nickname") or ""),
        "nums": str(x.get("nums") or ""),
        "type": int(x.get("type") or 0),
    }


def list_all(port):
    rooms = []
    for p in range(1, int(CFG.get("max_pages", 3)) + 1):
        d = appapi_request(port, "Home.getClassLiveNew", {"liveclassid": 1, "p": p})
        arr = (d or {}).get("data", {}).get("info", []) or []
        if not arr:
            break
        for x in arr:
            r = room_brief(x)
            if r:
                rooms.append(r)
        if len(arr) < 15:
            break
    # 去重
    seen = set()
    uniq = []
    for r in rooms:
        if r["uid"] in seen:
            continue
        seen.add(r["uid"])
        uniq.append(r)
    pool_post("/rooms", {"source": "list_all", "rooms": uniq})
    log("list_all rooms=%d" % len(uniq))
    if CFG.get("autofollow"):
        try:
            follow_all(port, uniq)
        except Exception as e:
            log("autofollow err: %s" % e)


def get_follows(port):
    out = []
    for p in range(1, int(CFG.get("max_pages", 3)) + 1):
        d = appapi_request(port, "User.getFollowsList", {"touid": CFG["uid"], "p": p})
        arr = (d or {}).get("data", {}).get("info", []) or []
        if not arr:
            break
        out.extend(arr)
        if len(arr) < 50:
            break
    return out


def follow_all(port, rooms):
    followed = {str(x.get("id")) for x in get_follows(port)}
    n = 0
    for r in rooms:
        if r["uid"] in followed:
            continue
        try:
            appapi_request(port, "User.setAttent", {"roomid": r.get("room_id", ""), "touid": r["uid"]})
            n += 1
            time.sleep(1.5)
        except Exception as e:
            log("setAttent %s err %s" % (r["uid"], e))
    if n:
        log("autofollow added=%d" % n)


def sync_follow(port):
    rooms = []
    for p in range(1, int(CFG.get("max_pages", 3)) + 1):
        d = appapi_request(port, "Home.getFollow", {"live_type": 0, "p": p})
        info = (d or {}).get("data", {}).get("info", [{}])
        arr = info[0].get("list", []) if info else []
        if not arr:
            break
        for x in arr:
            r = room_brief(x)
            if r:
                rooms.append(r)
        if len(arr) < 14:
            break
    seen = set()
    uniq = []
    for r in rooms:
        if r["uid"] in seen:
            continue
        seen.add(r["uid"])
        uniq.append(r)
    pool_post("/rooms", {"source": "follow", "rooms": uniq})
    log("sync_follow rooms=%d" % len(uniq))
    for r in uniq:
        try:
            d = appapi_request(port, "Live.enterRoomNew", {
                "liveuid": r["uid"], "stream": r["stream"],
                "city": "好像在火星", "mobileid": "",
            })
            info = (d or {}).get("data", {}).get("info", [{}])
            pull = info[0].get("pull") if info else None
            if pull:
                pool_post("/pull", {"slot": r["slot"], "uid": r["uid"], "stream": r["stream"], "pull": pull})
                log("pull ok slot=%s" % r["slot"])
            else:
                code = (d or {}).get("data", {}).get("code")
                msg = (d or {}).get("data", {}).get("msg")
                pool_post("/pull", {"slot": r["slot"], "error": "%s %s" % (code, msg)})
                log("pull fail slot=%s code=%s msg=%s" % (r["slot"], code, msg))
        except Exception as e:
            log("pull err slot=%s %s" % (r["slot"], e))
        time.sleep(0.2)


def do_pull(port, payload):
    slot = str(payload.get("slot") or "")
    stream = str(payload.get("stream") or "")
    uid = str(payload.get("uid") or slot)
    if not slot or not stream:
        return
    d = appapi_request(port, "Live.enterRoomNew", {
        "liveuid": uid, "stream": stream, "city": "好像在火星", "mobileid": "",
    })
    info = (d or {}).get("data", {}).get("info", [{}])
    pull = info[0].get("pull") if info else None
    if pull:
        pool_post("/pull", {"slot": slot, "uid": uid, "stream": stream, "pull": pull})
        log("demand pull ok slot=%s" % slot)
    else:
        code = (d or {}).get("data", {}).get("code")
        msg = (d or {}).get("data", {}).get("msg")
        pool_post("/pull", {"slot": slot, "error": "%s %s" % (code, msg)})
        log("demand pull fail slot=%s %s %s" % (slot, code, msg))


def main():
    HOME.mkdir(parents=True, exist_ok=True)
    log("watcher starting server=%s uid=%s" % (CFG["server"], CFG["uid"]))
    port = None
    last_hb = 0
    start_tanta()
    time.sleep(5)
    while True:
        try:
            if port is None:
                port = discover_port()
                if port is None:
                    start_tanta()
                    time.sleep(10)
                    continue
            now = time.time()
            if now - last_hb > 10:
                try:
                    pool_post("/heartbeat", {"port": port})
                except Exception:
                    pass
                last_hb = now
            task = pool_get("/cmd", timeout=10)
            if not task:
                time.sleep(2)
                continue
            kind = task.get("kind")
            payload = task.get("payload") or {}
            log("task %s %s" % (kind, json.dumps(payload, ensure_ascii=False)[:200]))
            if kind == "list_all":
                list_all(port)
            elif kind == "sync_follow":
                sync_follow(port)
            elif kind == "pull":
                do_pull(port, payload)
        except Exception as e:
            log("loop err: %s" % e)
            # app 重启/端口变了就重新发现
            if "Connection refused" in str(e) or "urlopen" in str(e) or "timed out" in str(e):
                port = None
            time.sleep(2)


if __name__ == "__main__":
    main()
