#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tanta phone-side watcher v2 (Probe bridge)
- 不再从外部进程调 appapi（netshield 会拒）；改为通过改包 v23 的 App 内 Probe 中转：
  写 /sdcard/Download/tanta_cmd，读 /sdcard/Download/tanta_probe.json
- 轮询东京服务器 /cmd，把结果 POST 回 /rooms、/pull
- 心跳 /heartbeat
"""
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HOME = Path.home() / "tanta_watcher"
CONFIG = HOME / "config.json"
LOG = HOME / "watcher.log"
CMD_FILE = "/sdcard/Download/tanta_cmd"
OUT_FILE = "/sdcard/Download/tanta_probe.json"

DEFAULT = {
    "server": "https://pool.tutopool.loc.cc",
    "pool_token": "",
    "uid": "2067270",
    "app_version": "3.9.2.5",
    "autofollow": True,
}

try:
    CFG = dict(DEFAULT)
    CFG.update(json.loads(CONFIG.read_text(encoding="utf-8")))
except Exception as e:
    CFG = dict(DEFAULT)
    print("config err", e)


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + str(msg)
    try:
        HOME.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass
    print(line, flush=True)


def su_cmd(cmd):
    """以 root 身份在 Android 外壳执行文件读写（绕 Termux 存储权限）"""
    env = {"PATH": "/system/bin:/product/bin:/debug_ramdisk", "HOME": "/root"}
    for su in ("/product/bin/su", "/debug_ramdisk/magisk", "su"):
        try:
            p = subprocess.run([su, "-c", cmd], env=env, capture_output=True, text=True, timeout=10)
            if p.returncode == 0:
                return p.stdout
        except Exception:
            continue
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return ""


def pool_get(path, timeout=12):
    req = urllib.request.Request(
        CFG["server"].rstrip("/") + path,
        headers={"X-Pool-Token": CFG["pool_token"],
                 "User-Agent": "TantaWatcher/2.0 (Android; Linux)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            return json.loads(raw.decode("utf-8")) if raw else None
    except urllib.error.HTTPError as e:
        log("pool_get %s HTTP %s token_len=%s body=%s" % (path, e.code, len(CFG["pool_token"]), e.read()[:200]))
        return None


def pool_post(path, body, timeout=20):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        CFG["server"].rstrip("/") + path,
        data=data,
        headers={"X-Pool-Token": CFG["pool_token"], "Content-Type": "application/json",
                 "User-Agent": "TantaWatcher/2.0 (Android; Linux)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            return json.loads(raw.decode("utf-8")) if raw else None
    except urllib.error.HTTPError as e:
        log("pool_post %s HTTP %s token_len=%s body=%s" % (path, e.code, len(CFG["pool_token"]), e.read()[:200]))
        return None


def write_cmd(text):
    esc = text.replace("'", "'\\''")
    su_cmd("echo '%s' > %s; chmod 666 %s" % (esc, CMD_FILE, CMD_FILE))
    log("cmd -> " + text)


def wait_probe(expect, timeout=20):
    end = time.time() + timeout
    seen = ""
    while time.time() < end:
        raw = su_cmd("cat " + OUT_FILE).strip()
        if raw != seen:
            log("probe file: " + raw[:300])
            seen = raw
        if raw:
            try:
                d = json.loads(raw)
                if str(d.get("cmd", "")).startswith(expect):
                    return d
            except Exception:
                pass
        time.sleep(0.7)
    log("probe timeout: " + expect)
    return None


def brief(x):
    uid = str(x.get("uid") or x.get("id") or "")
    stream = str(x.get("stream") or "")
    if not uid or not stream:
        return None
    return {
        "slot": uid, "uid": uid, "stream": stream,
        "room_id": str(x.get("room_id") or ""),
        "title": str(x.get("title") or ""),
        "nickname": str(x.get("user_nickname") or x.get("nickname") or ""),
        "nums": str(x.get("nums") or ""),
        "type": int(x.get("type") or 0),
    }


def sync_login_state():
    """v23 每次安装都是新游客号；从 shared_prefs 读 uid/token 同步到服务器 config"""
    pkg = "peeuhhg.fxhfwv.qcwncp"
    raw = su_cmd("cat /data/data/%s/shared_prefs/SharedPreferences.xml 2>/dev/null" % pkg)
    if "uid" not in raw:
        lst = su_cmd("ls /data/data/%s/shared_prefs/ 2>/dev/null" % pkg)
        for name in re.findall(r"[\w.]+\.xml", lst):
            content = su_cmd("cat /data/data/%s/shared_prefs/%s" % (pkg, name.strip()))
            if '"uid"' in content and '"token"' in content:
                raw = content
                break
    m_uid = re.search(r'name="uid">(.*?)<', raw)
    m_tok = re.search(r'name="token">(.*?)<', raw)
    if m_uid and m_tok and m_tok.group(1):
        uid, tok = m_uid.group(1), m_tok.group(1)
        if uid != CFG.get("uid") and uid not in ("-9999", ""):
            try:
                pool_post("/login_state", {"uid": uid, "token": tok})
                log("login_state synced uid=%s token_len=%d" % (uid, len(tok)))
            except Exception as e:
                log("login_state err " + str(e))
        else:
            log("login_state unchanged uid=%s" % uid)
    else:
        log("login_state not found (v23 not logged in yet?)")


def post_diag(reason):
    try:
        raw = su_cmd("tail -60 " + str(LOG))
        import base64 as b64
        pool_post_diag({"source": "watcher", "reason": reason, "log_b64": b64.b64encode(raw.encode()).decode()})
    except Exception as e:
        log("post_diag err " + str(e))


def pool_post_diag(body, timeout=15):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        CFG["server"].rstrip("/") + "/diag",
        data=data,
        headers={"Content-Type": "application/json",
                 "User-Agent": "TantaWatcher/2.0 (Android; Linux)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        r.read()


def do_list_all():
    tag = "list_all #%d" % int(time.time())
    write_cmd(tag)
    d = wait_probe(tag)
    if not d or d.get("code") != 0:
        log("list_all failed")
        post_diag("list_all_failed")
        return
    data = d.get("data") or {}
    info = data.get("info") or []
    arr = info[0].get("list", []) if (info and isinstance(info[0], dict) and "list" in info[0]) else info
    rooms = []
    for x in arr:
        r = brief(x)
        if r:
            rooms.append(r)
    pool_post("/rooms", {"source": "list_all", "rooms": rooms})
    log("list_all rooms=%d" % len(rooms))
    if CFG.get("autofollow"):
        try:
            follow_new(rooms)
        except Exception as e:
            log("autofollow err " + str(e))


def follow_new(rooms):
    # 读已关注集合（一次 follow 命令）
    ftag = "follow #%d" % int(time.time())
    write_cmd(ftag)
    fd = wait_probe(ftag)
    followed = set()
    if fd and fd.get("code") == 0:
        finfo = (fd.get("data") or {}).get("data", {}).get("info", [{}])
        arr = finfo[0].get("list", []) if finfo else []
        for x in arr:
            if x.get("uid"):
                followed.add(str(x["uid"]))
    added = 0
    for r in rooms:
        if r["uid"] in followed:
            continue
        tag = "followadd %s #%d" % (r["uid"], int(time.time() * 1000) % 100000000)
        write_cmd(tag)
        ad = wait_probe(tag, timeout=8)
        if ad and ad.get("code") == 0:
            added += 1
    if added:
        log("autofollow added=%d" % added)


def do_sync_follow():
    tag = "follow #%d" % int(time.time())
    write_cmd(tag)
    d = wait_probe(tag)
    if not d or d.get("code") != 0:
        log("sync_follow failed")
        return
    info = (d.get("data") or {}).get("data", {}).get("info", [{}])
    arr = info[0].get("list", []) if info else []
    rooms = []
    for x in arr:
        r = brief(x)
        if r:
            rooms.append(r)
    pool_post("/rooms", {"source": "follow", "rooms": rooms})
    log("sync_follow rooms=%d" % len(rooms))
    for r in rooms:
        ptag = "pull %s %s #%d" % (r["uid"], r["stream"], int(time.time() * 1000) % 100000000)
        write_cmd(ptag)
        pd = wait_probe(ptag, timeout=10)
        if pd and pd.get("code") == 0:
            pinfo = (pd.get("data") or {}).get("data", {}).get("info", [{}])
            pull = pinfo[0].get("pull") if pinfo else None
            if pull:
                pool_post("/pull", {"slot": r["slot"], "uid": r["uid"], "stream": r["stream"], "pull": pull})
                log("pull ok slot=%s" % r["slot"])
            else:
                log("pull empty slot=%s" % r["slot"])
        else:
            log("pull fail slot=%s" % r["slot"])


def do_pull(payload):
    slot = str(payload.get("slot") or "")
    stream = str(payload.get("stream") or "")
    uid = str(payload.get("uid") or slot)
    if not slot or not stream:
        return
    tag = "pull %s %s #%d" % (uid, stream, int(time.time() * 1000) % 100000000)
    write_cmd(tag)
    d = wait_probe(tag, timeout=10)
    if d and d.get("code") == 0:
        info = (d.get("data") or {}).get("data", {}).get("info", [{}])
        pull = info[0].get("pull") if info else None
        if pull:
            pool_post("/pull", {"slot": slot, "uid": uid, "stream": stream, "pull": pull})
            log("demand pull ok slot=%s" % slot)
        else:
            pool_post("/pull", {"slot": slot, "error": "no pull"})
    else:
        pool_post("/pull", {"slot": slot, "error": "probe fail"})


def main():
    log("probe-watcher starting server=%s" % CFG["server"])
    last_hb = 0
    while True:
        try:
            now = time.time()
            if now - last_hb > 10:
                try:
                    pool_post("/heartbeat", {"bridge": "probe"})
                except Exception as e:
                    log("heartbeat err " + str(e))
                last_hb = now
            task = pool_get("/cmd", timeout=10)
            if not task:
                time.sleep(2)
                continue
            kind = task.get("kind")
            payload = task.get("payload") or {}
            log("task " + kind)
            if kind == "login_state":
                sync_login_state()
            elif kind == "list_all":
                sync_login_state()
                do_list_all()
            elif kind == "sync_follow":
                do_sync_follow()
            elif kind == "pull":
                do_pull(payload)
        except Exception as e:
            log("loop err " + str(e))
            time.sleep(2)


if __name__ == "__main__":
    main()
