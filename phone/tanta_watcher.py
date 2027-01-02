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
CMD_FILE = "/data/data/peeuhhg.fxhfwv.qcwncp/files/tanta_cmd"
OUT_FILE = "/data/data/peeuhhg.fxhfwv.qcwncp/files/tanta_probe.json"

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
    PKGDIR = "/data/data/peeuhhg.fxhfwv.qcwncp"
    # root 写文件会带 magisk 域 SELinux 标签，App 读不到；必须 chown+chcon 回 App 自己的上下文
    su_cmd("mkdir -p %s/files" % PKGDIR)
    su_cmd("echo '%s' > %s" % (esc, CMD_FILE))
    uid = su_cmd("stat -c %%u %s 2>/dev/null" % PKGDIR).strip()
    if uid.isdigit():
        su_cmd("chown %s:%s %s" % (uid, uid, CMD_FILE))
    ctx = su_cmd("ls -Zd %s/files 2>/dev/null" % PKGDIR).split()[0]
    if ctx.startswith("u:object_r"):
        su_cmd("chcon %s %s" % (ctx, CMD_FILE))
    su_cmd("chmod 666 %s" % CMD_FILE)
    back = su_cmd("cat %s 2>/dev/null" % CMD_FILE).strip()
    log("cmd -> %s (readback: %s)" % (text, back[:120] if back else "EMPTY"))
    return back


def wait_probe(expect, timeout=20):
    end = time.time() + timeout
    seen = ""
    while time.time() < end:
        raw = su_cmd("cat " + OUT_FILE + " 2>/dev/null").strip()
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
    log("probe timeout: " + expect + " | app_alive=" + (app_alive() or "NO"))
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


APK_SEEN = HOME / "apk_seen.json"


def _load_seen():
    try:
        return json.loads(APK_SEEN.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_seen(d):
    try:
        APK_SEEN.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def check_new_apk():
    """App 每次更新 = 从网址下载新 APK。发现 /sdcard/Download 里新 APK → 传服务器注入签名 → 安装"""
    out = su_cmd("stat -c '%n|%s|%Y' /sdcard/Download/*.apk 2>/dev/null").strip()
    if not out:
        return
    seen = _load_seen()
    for line in out.splitlines():
        parts = line.split("|")
        if len(parts) != 3:
            continue
        name, size, mtime = parts[0], parts[1], parts[2]
        try:
            size = int(size); mtime = int(mtime)
        except Exception:
            continue
        if size < 20000000:
            continue
        key = name + ":" + str(size) + ":" + str(mtime)
        if key in seen:
            continue
        log("new apk detected: %s (%d bytes)" % (name, size))
        try:
            r = pool_post_raw("/patch", name)
            if not r or not r.get("ok"):
                log("patch failed: %s" % (r,))
                seen[key] = "failed"
                _save_seen(seen)
                continue
            log("patch ok: %s" % (r,))
            dst = "/data/local/tmp/tanta_patched.apk"
            if not download_file("/patched.apk", HOME / "tanta_patched.apk"):
                log("download patched failed")
                continue
            su_cmd("cp %s %s; chmod 644 %s" % (HOME / "tanta_patched.apk", dst, dst))
            res = su_cmd("pm install -r %s 2>&1" % dst)
            log("pm install: %s" % res.strip()[:200])
            seen[key] = "installed"
            _save_seen(seen)
            su_cmd("monkey -p " + find_pkg() + " -c android.intent.category.LAUNCHER 1 2>&1")
        except Exception as e:
            log("apk update err " + str(e))


def pool_post_raw(path, apk_path):
    """把 APK 原始字节 POST 到 /patch，返回 JSON"""
    import urllib.error
    data = open(apk_path, "rb").read()
    req = urllib.request.Request(
        CFG["server"].rstrip("/") + path, data=data,
        headers={"X-Pool-Token": CFG["pool_token"],
                 "Content-Type": "application/octet-stream",
                 "User-Agent": "TantaWatcher/2.0 (Android; Linux)"})
    try:
        with urllib.request.urlopen(req, timeout=1200) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"ok": False, "http": e.code, "body": e.read()[:300].decode("utf-8", "replace")}


def download_file(path, dst):
    import urllib.error
    req = urllib.request.Request(CFG["server"].rstrip("/") + path,
                                 headers={"X-Pool-Token": CFG["pool_token"],
                                          "User-Agent": "TantaWatcher/2.0 (Android; Linux)"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            with open(dst, "wb") as f:
                f.write(r.read())
        return True
    except Exception as e:
        log("download err " + str(e))
        return False


def find_pkg():
    """动态发现探他包名：App 每次更新包名会变（如 peeuhhg.fxhfwv.qcwncp）"""
    cached = CFG.get("app_package")
    if cached:
        return cached
    out = su_cmd("pm list packages 2>/dev/null | grep -i fxhfwv").strip()
    cands = [x.replace("package:", "").strip() for x in out.splitlines() if x.strip()]
    if not cands:
        cands = ["peeuhhg.fxhfwv.qcwncp"]
    pkg = cands[0]
    CFG["app_package"] = pkg
    log("detected pkg " + pkg)
    return pkg


def app_alive():
    raw = su_cmd("pidof " + find_pkg() + " 2>/dev/null").strip()
    return raw or None


def start_app():
    pkg = find_pkg()
    for c in ("monkey -p " + pkg + " -c android.intent.category.LAUNCHER 1",
              "am start -n " + pkg + "/com.yunbao.phonelive.activity.LauncherActivity"):
        out = su_cmd(c + " 2>&1").strip()
        log("start_app via %s -> %s" % (c.split()[0], out[:150]))
        if out and "Error" not in out and "Exception" not in out:
            return True
    return False


def probe_logcat():
    return su_cmd("logcat -d -s TANTA-PROBE 2>/dev/null | tail -30")


def app_info():
    out = []
    raw = su_cmd("pm path " + find_pkg() + " 2>/dev/null").strip()
    out.append("pm_path=" + raw.replace("\n", " | "))
    path = raw.split(":")[-1].strip() if ":" in raw else ""
    if path:
        out.append("apk_ts=" + su_cmd("stat -c %y %s " + path + " 2>/dev/null").strip())
        out.append("dex3=" + su_cmd("unzip -p " + path + " classes3.dex 2>/dev/null | wc -c").strip())
    out.append("lastCmd_file=" + su_cmd("cat /sdcard/Download/tanta_cmd 2>/dev/null").strip()[:200])
    out.append("probe_out=" + su_cmd("cat /sdcard/Download/tanta_probe.json 2>/dev/null").strip()[:200])
    return "\n".join(out)


def post_diag(reason):
    try:
        raw = su_cmd("tail -60 " + str(LOG))
        import base64 as b64
        body = {
            "source": "watcher", "reason": reason,
            "log_b64": b64.b64encode(raw.encode()).decode(),
            "app_alive": app_alive() or "",
            "probe_logcat_b64": b64.b64encode(probe_logcat().encode()).decode(),
            "app_info": app_info(),
        }
        pool_post_diag(body)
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
            try:
                check_new_apk()
            except Exception as e:
                log("check_new_apk err " + str(e))
            if not app_alive():
                log("v23 dead, trying start_app")
                start_app()
                time.sleep(6)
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
