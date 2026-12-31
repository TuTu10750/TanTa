#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tanta 预热池 / 东京服务器
- 手机 watcher 通过 /cmd 取任务，执行 App 本地 appapi，POST /rooms /pull 回来
- Rex 读 /rooms.json；免费时段显示全部在播，付费时段只显示已预热且在出片
"""
import json
import os
import re
import shutil
import subprocess
import threading
import time
from collections import deque
from datetime import datetime, time as dtime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
try:
    from zoneinfo import ZoneInfo
except Exception:
    ZoneInfo = None

BASE = Path(__file__).resolve().parent
HLS = Path("/var/www/hls")
LOG_DIR = BASE / "logs"
BOOTSTRAP_DIR = BASE / "bootstrap"
DIAG_DIR = BASE / "diag"
HLS.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)
BOOTSTRAP_DIR.mkdir(parents=True, exist_ok=True)
DIAG_DIR.mkdir(parents=True, exist_ok=True)

TOKEN = (BASE / "token.txt").read_text().strip() if (BASE / "token.txt").exists() else "change-me"
BOOTSTRAP_SECRET = (BASE / "bootstrap_secret.txt").read_text().strip() if (BASE / "bootstrap_secret.txt").exists() else ""
PORT = int(os.environ.get("POOL_PORT", "18088"))
MAX_FREE_SLOTS = int(os.environ.get("MAX_FREE_SLOTS", "12"))
MAX_POOL_SLOTS = int(os.environ.get("MAX_POOL_SLOTS", "8"))

LOCK = threading.Lock()
STATE = {
    "mode": "free",
    "rooms_all": [],
    "rooms_follow": [],
    "updated_all": 0.0,
    "updated_follow": 0.0,
    "watcher_at": 0.0,
}
QUEUE = deque()
PROCS = {}
LAST_TASK = {}


def now_cn():
    if ZoneInfo:
        return datetime.now(ZoneInfo("Asia/Shanghai"))
    return datetime.now()


MODE_OVERRIDE = os.environ.get("MODE_OVERRIDE", "").strip()


def mode_for(dt):
    if MODE_OVERRIDE:
        return MODE_OVERRIDE
    t = dt.time()
    if dtime(19, 40) <= t < dtime(20, 0):
        return "warm"
    if t >= dtime(20, 0) or t < dtime(1, 0):
        return "paid"
    return "free"


def slot_of(r):
    return str(r.get("slot") or r.get("uid") or r.get("id") or "").strip()


def safe_slot(s):
    s = re.sub(r"[^0-9A-Za-z_-]", "", str(s or ""))
    return s[:64]


def hls_alive(slot):
    d = HLS / safe_slot(slot)
    f = d / "live.m3u8"
    try:
        return f.exists() and f.stat().st_size > 0 and (time.time() - f.stat().st_mtime) < 35
    except Exception:
        return False


def alive_slots():
    return {s for s in PROCS.keys() if hls_alive(s)}


def stop_slot(slot):
    p = PROCS.pop(slot, None)
    if p is not None:
        try:
            p.terminate()
            p.wait(timeout=5)
        except Exception:
            try: p.kill()
            except Exception: pass


def stop_all():
    for s in list(PROCS.keys()):
        stop_slot(s)


def hls_stale_since(slot):
    d = HLS / slot
    m = d / "live.m3u8"
    try:
        return time.time() - m.stat().st_mtime
    except Exception:
        return 9999.0


def start_ffmpeg(slot, pull):
    slot = safe_slot(slot)
    if not slot or not pull or not str(pull).startswith("rtmp://"):
        return False
    old = PROCS.get(slot)
    if old is not None and old.poll() is None:
        if hls_stale_since(slot) < 45:
            return True
        try:
            old.kill()
        except Exception:
            pass
        PROCS.pop(slot, None)
    d = HLS / slot
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    log = open(LOG_DIR / f"ffmpeg-{slot}.log", "ab")
    cmd = [
        "ffmpeg", "-hide_banner", "-loglevel", "error",
        "-rw_timeout", "15000000",
        "-i", str(pull),
        "-c", "copy", "-f", "hls",
        "-hls_time", "4", "-hls_list_size", "20",
        "-hls_flags", "delete_segments+omit_endlist",
        "-hls_segment_filename", str(d / "seg%03d.ts"),
        str(d / "live.m3u8"),
    ]
    try:
        p = subprocess.Popen(cmd, stdout=log, stderr=log, start_new_session=True)
        PROCS[slot] = p
        return True
    except Exception:
        try: log.close()
        except Exception: pass
        return False


def prune_free_slots():
    # 免费时段点播只保留最近 MAX_FREE_SLOTS 路
    dirs = []
    for d in HLS.iterdir():
        if d.is_dir():
            try: dirs.append((d.stat().st_mtime, d.name))
            except Exception: pass
    dirs.sort(reverse=True)
    keep = set(s for _, s in dirs[:MAX_FREE_SLOTS])
    for _, s in dirs[MAX_FREE_SLOTS:]:
        stop_slot(s)
        shutil.rmtree(HLS / s, ignore_errors=True)


def log_line(msg):
    try:
        with open(LOG_DIR / "server_events.log", "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + str(msg) + "\n")
    except Exception:
        pass


def enqueue(kind, payload=None, key=None, min_interval=0):
    key = key or kind
    now = time.time()
    if min_interval and now - LAST_TASK.get(key, 0) < min_interval:
        return False
    if kind in ("list_all", "sync_follow") and any(t.get("kind") == kind for t in QUEUE):
        return False
    LAST_TASK[key] = now
    QUEUE.append({"kind": kind, "payload": payload or {}, "ts": now})
    return True


def public_rooms():
    with LOCK:
        mode = STATE["mode"]
        allr = list(STATE["rooms_all"])
        foll = list(STATE["rooms_follow"])
        ua = STATE["updated_all"]
        uf = STATE["updated_follow"]
    now = time.time()
    out = []
    if mode == "free":
        src = allr if now - ua < 180 else []
        for r in src:
            item = dict(r)
            slot = slot_of(item)
            if not slot:
                continue
            item["slot"] = slot
            item["live"] = True
            item["prewarmed"] = hls_alive(slot)
            item["demand"] = True
            item["url"] = f"/hls/{slot}/live.m3u8"
            out.append(item)
    elif mode == "warm":
        src = foll if now - uf < 180 else []
        for r in src:
            item = dict(r)
            slot = slot_of(item)
            if not slot:
                continue
            item["slot"] = slot
            item["live"] = True
            item["prewarmed"] = hls_alive(slot)
            item["demand"] = True
            item["url"] = f"/hls/{slot}/live.m3u8"
            out.append(item)
    else:
        # paid 模式直接扫 HLS 目录：服务重启不丢已预热房间
        meta = {}
        for r in (foll + allr):
            sl = slot_of(r)
            if sl:
                meta[sl] = r
        for d in sorted(HLS.iterdir()):
            if not d.is_dir():
                continue
            slot = safe_slot(d.name)
            if not slot or not hls_alive(slot):
                continue
            item = dict(meta.get(slot, {}))
            item["slot"] = slot
            item["live"] = True
            item["prewarmed"] = True
            item["demand"] = False
            item["url"] = f"/hls/{slot}/live.m3u8"
            out.append(item)
    return {"mode": mode, "updated": max(ua, uf), "count": len(out), "watcher_age": int(now - STATE["watcher_at"]) if STATE["watcher_at"] else -1, "rooms": out}


def scheduler():
    last_mode = None
    last_free = 0.0
    last_warm = 0.0
    last_prewarm = 0.0
    last_prune = 0.0
    last_repull = 0.0
    while True:
        now = time.time()
        dt = now_cn()
        m = mode_for(dt)
        with LOCK:
            STATE["mode"] = m
        if m != last_mode:
            last_mode = m
            # 进入 paid 时不杀已有连接：正在拉的 ffmpeg 必须保住，锁内无法重新拿 key
        if m == "free":
            if now - last_free > 30:
                enqueue("list_all", {}, key="list_all", min_interval=20)
                last_free = now
            if now - last_prune > 30:
                prune_free_slots()
                last_prune = now
            if now - last_repull > 30:
                last_repull = now
                with LOCK:
                    allr = {slot_of(r): r for r in STATE["rooms_all"]}
                for slot, r in list(allr.items()):
                    if hls_stale_since(slot) > 30 and PROCS.get(slot) is not None:
                        stop_slot(slot)
                        enqueue("pull", {"slot": slot, "stream": r.get("stream", ""), "uid": slot},
                                key="pull:" + slot, min_interval=30)
        elif m == "warm":
            if now - last_warm > 10:
                enqueue("sync_follow", {}, key="sync_follow", min_interval=8)
                enqueue("list_all", {}, key="list_all", min_interval=20)
                last_warm = now
            if now - last_prewarm > 30:
                last_prewarm = now
                # 自动补关注：在播但还没关注的主播，逐轮补上（每 slot 10 分钟一次）
                with LOCK:
                    foll_slots = set(slot_of(r) for r in STATE["rooms_follow"] if now - STATE["updated_follow"] < 180)
                    all_rooms = list(STATE["rooms_all"]) if now - STATE["updated_all"] < 180 else []
                added = 0
                if len(foll_slots) >= 20:
                    all_rooms = []
                for r in all_rooms:
                    if added >= 3 or len(foll_slots) + added >= 20:
                        break
                    sl = slot_of(r)
                    if not sl or sl in foll_slots:
                        continue
                    if enqueue("followadd", {"slot": sl, "roomid": str(r.get("room_id") or "")},
                               key="followadd:" + sl, min_interval=600):
                        added += 1
                if added:
                    log_line("autofollow enqueue=%d" % added)
            if now - last_prewarm > 25:
                with LOCK:
                    foll = [r for r in STATE["rooms_follow"] if now - STATE["updated_follow"] < 180]
                used = len(alive_slots())
                # 按在线人数降序，优先预热常驻高人气房
                foll_sorted = sorted(foll, key=lambda x: int(x.get("nums") or 0), reverse=True)
                for r in foll_sorted:
                    if used >= MAX_POOL_SLOTS:
                        break
                    slot = slot_of(r)
                    if not slot or slot in alive_slots():
                        continue
                    if PROCS.get(slot) is not None:
                        stop_slot(slot)
                    if enqueue("pull", {"slot": slot, "stream": r.get("stream", ""), "uid": slot},
                               key="pull:" + slot, min_interval=45):
                        used += 1
        # 01:00 清池
        if dt.hour == 1 and dt.minute < 2:
            if now - LAST_TASK.get("daily_clean", 0) > 3600:
                stop_all()
                try:
                    subprocess.run(["pkill", "-f", "ffmpeg.*-i rtmp://pull.rovwtn.cn"], timeout=5)
                except Exception:
                    pass
                for d in list(HLS.iterdir()):
                    if d.is_dir():
                        shutil.rmtree(d, ignore_errors=True)
                with LOCK:
                    STATE["rooms_all"] = []
                    STATE["rooms_follow"] = []
                    STATE["updated_all"] = 0
                    STATE["updated_follow"] = 0
                LAST_TASK["daily_clean"] = now
        time.sleep(2)


class Handler(BaseHTTPRequestHandler):
    server_version = "TantaPool/1.0"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        pass

    def cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Pool-Token")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")

    def send_json(self, code, obj):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.cors()
        self.end_headers()
        self.wfile.write(data)

    def token_ok(self):
        return self.headers.get("X-Pool-Token", "") == TOKEN

    def body_json(self):
        n = int(self.headers.get("Content-Length", "0") or 0)
        raw = b""
        if n > 0:
            try:
                raw = self.rfile.read(n)
            except Exception:
                raw = b""
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception as e:
            try:
                open(BASE / "logs" / "bad_body.bin", "wb").write(raw)
                log_line("body_json err len=%d n=%d %s saved bad_body.bin" % (len(raw), n, e))
            except Exception:
                pass
            return {}

    def do_OPTIONS(self):
        self.send_response(204)
        self.cors()
        self.end_headers()

    def do_GET(self):
        u = urlparse(self.path)
        p = u.path
        if p == "/" or p == "/health":
            with LOCK:
                return self.send_json(200, {
                    "ok": True, "mode": STATE["mode"], "port": PORT,
                    "watcher_age": int(time.time() - STATE["watcher_at"]) if STATE["watcher_at"] else -1,
                    "rooms": len(STATE["rooms_all"]),
                    "procs": len(PROCS),
                })
        if p in ("/rooms.json", "/rooms_all.json"):
            return self.send_json(200, public_rooms())
        if p == "/config.json":
            return self.send_json(200, {"max_free_slots": MAX_FREE_SLOTS, "max_pool_slots": MAX_POOL_SLOTS})
        if p == "/demand":
            q = parse_qs(u.query)
            slot = safe_slot((q.get("slot") or q.get("uid") or [""])[0])
            stream = (q.get("stream") or [""])[0]
            if not slot or not stream:
                return self.send_json(400, {"ok": False, "error": "slot/stream required"})
            with LOCK:
                if STATE["mode"] == "paid":
                    return self.send_json(403, {"ok": False, "error": "paid mode; only prewarmed rooms"})
            if hls_alive(slot):
                return self.send_json(200, {"ok": True, "ready": True, "url": f"/hls/{slot}/live.m3u8"})
            enqueue("pull", {"slot": slot, "stream": stream, "uid": slot}, key="pull:" + slot, min_interval=1)
            return self.send_json(202, {"ok": True, "ready": False, "url": f"/hls/{slot}/live.m3u8"})
        if p == "/cmd":
            if not self.token_ok():
                return self.send_json(401, {"ok": False})
            # Termux 侧 watcher 只负责保活（拉起被系统杀掉的 App），不再抢任务；
            # 任务统一由 App 内 Probe 取走执行。
            if "TantaWatcher" in (self.headers.get("User-Agent") or ""):
                self.send_response(204); self.cors(); self.end_headers(); return
            if not QUEUE:
                self.send_response(204); self.cors(); self.end_headers(); return
            with LOCK:
                task = QUEUE.popleft()
            return self.send_json(200, task)
        if p == "/apk":
            f = BASE / "tanta-v23.apk"
            if not f.is_file():
                return self.send_json(404, {"ok": False})
            data = f.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/vnd.android.package-archive")
            self.send_header("Content-Length", str(len(data)))
            self.cors()
            self.end_headers()
            self.wfile.write(data)
            return
        if p.startswith("/bootstrap/"):
            # /bootstrap/<secret>/<file>
            parts = p.split("/")
            if len(parts) < 4 or not BOOTSTRAP_SECRET or parts[2] != BOOTSTRAP_SECRET:
                return self.send_json(404, {"ok": False})
            name = re.sub(r"[^0-9A-Za-z_.-]", "", parts[3])
            if not name:
                return self.send_json(404, {"ok": False})
            if name == "setup.sh" or name == "repair.sh":
                tpl_name = "setup.template.sh" if name == "setup.sh" else "repair.template.sh"
                tpl = (BOOTSTRAP_DIR / tpl_name).read_text(encoding="utf-8")
                host = self.headers.get("Host", "")
                base = "https://" + host + "/bootstrap/" + BOOTSTRAP_SECRET
                data = tpl.replace("__BASE__", base).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/x-shellscript; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.cors(); self.end_headers(); self.wfile.write(data)
                return
            f = BOOTSTRAP_DIR / name
            if not f.is_file():
                return self.send_json(404, {"ok": False})
            data = f.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.cors(); self.end_headers(); self.wfile.write(data)
            return
        if p.startswith("/hls/"):
            rel = p[len("/hls/"):]
            if ".." in rel or rel.startswith("/"):
                return self.send_json(403, {"ok": False})
            f = HLS / rel
            if not f.is_file():
                return self.send_json(404, {"ok": False})
            data = f.read_bytes()
            self.send_response(200)
            if f.suffix == ".m3u8":
                self.send_header("Content-Type", "application/vnd.apple.mpegurl")
            elif f.suffix == ".ts":
                self.send_header("Content-Type", "video/mp2t")
            else:
                self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-cache")
            self.cors()
            self.end_headers()
            self.wfile.write(data)
            return
        return self.send_json(404, {"ok": False})

    def do_POST(self):
        u = urlparse(self.path)
        p = u.path
        if p == "/login_state":
            body = self.body_json()
            uid = str(body.get("uid") or "").strip()
            tok = str(body.get("token") or "").strip()
            if not uid or not tok:
                return self.send_json(400, {"ok": False})
            cfgp = BASE / "bootstrap" / "config.json"
            try:
                cfg = json.loads(cfgp.read_text(encoding="utf-8"))
                cfg["uid"] = uid
                cfg["app_token"] = tok
                cfgp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
                log_line("login_state uid=%s token_len=%d" % (uid, len(tok)))
                return self.send_json(200, {"ok": True})
            except Exception as e:
                return self.send_json(500, {"ok": False, "error": str(e)})
        body = self.body_json()
        if p.startswith("/bootstrap/") and p.endswith("/diag"):
            parts = p.split("/")
            if len(parts) < 4 or not BOOTSTRAP_SECRET or parts[2] != BOOTSTRAP_SECRET:
                return self.send_json(404, {"ok": False})
            try:
                (DIAG_DIR / "last.json").write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
                with open(DIAG_DIR / "diag.log", "a", encoding="utf-8") as f:
                    f.write(json.dumps(body, ensure_ascii=False) + "\n")
            except Exception:
                pass
            return self.send_json(200, {"ok": True})
        if p == "/diag":
            # 免鉴权诊断入口：仅接受 watcher 上传日志
            try:
                (DIAG_DIR / "last.json").write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
                with open(DIAG_DIR / "diag.log", "a", encoding="utf-8") as f:
                    f.write(json.dumps(body, ensure_ascii=False) + "\n")
            except Exception:
                pass
            return self.send_json(200, {"ok": True})
        if not self.token_ok():
            return self.send_json(401, {"ok": False})
        if p == "/heartbeat":
            with LOCK:
                STATE["watcher_at"] = time.time()
            return self.send_json(200, {"ok": True, "mode": STATE["mode"]})
        if p == "/probe_result":
            kind = str(body.get("kind") or "")
            code = body.get("code")
            if kind == "list_all" and code == 0:
                rooms = [r for r in body.get("rooms") or [] if isinstance(r, dict)]
                clean = []
                seen = set()
                for r in rooms:
                    slot = slot_of(r)
                    if not slot or slot in seen: continue
                    seen.add(slot)
                    r = dict(r); r["slot"] = slot
                    clean.append(r)
                with LOCK:
                    STATE["rooms_all"] = clean
                    STATE["updated_all"] = time.time()
                log_line("probe list_all rooms=%d raw=%s" % (len(clean), str(body.get("raw"))[:600] if body.get("raw") else "NONE"))
                return self.send_json(200, {"ok": True, "count": len(clean)})
            if kind == "follow" and code == 0:
                rooms = [r for r in body.get("rooms") or [] if isinstance(r, dict)]
                clean = []
                for r in rooms:
                    slot = slot_of(r)
                    if not slot: continue
                    r = dict(r); r["slot"] = slot
                    clean.append(r)
                with LOCK:
                    STATE["rooms_follow"] = clean
                    STATE["updated_follow"] = time.time()
                log_line("probe follow rooms=%d" % len(clean))
                return self.send_json(200, {"ok": True, "count": len(clean)})
            if kind == "followadd":
                log_line("probe followadd slot=%s code=%s isattent=%s" % (body.get("slot"), code, body.get("isattent")))
                return self.send_json(200, {"ok": True})
            if kind == "pull":
                slot = safe_slot(body.get("slot", ""))
                pull = body.get("pull", "")
                if not slot:
                    return self.send_json(400, {"ok": False})
                if body.get("code") == 0 and pull:
                    ok = start_ffmpeg(slot, pull)
                    log_line("probe pull slot=%s ok=%s" % (slot, ok))
                    return self.send_json(200, {"ok": bool(ok)})
                log_line("probe pull slot=%s fail code=%s" % (slot, body.get("code")))
                return self.send_json(200, {"ok": False})
            log_line("probe_result kind=%s code=%s" % (kind, code))
            return self.send_json(200, {"ok": True})
        if p == "/rooms":
            source = body.get("source", "list_all")
            rooms = body.get("rooms") or []
            clean = []
            for r in rooms:
                if not isinstance(r, dict):
                    continue
                slot = slot_of(r)
                if not slot:
                    continue
                r = dict(r)
                r["slot"] = slot
                clean.append(r)
            with LOCK:
                if source == "follow":
                    STATE["rooms_follow"] = clean
                    STATE["updated_follow"] = time.time()
                else:
                    STATE["rooms_all"] = clean
                    STATE["updated_all"] = time.time()
            return self.send_json(200, {"ok": True, "count": len(clean)})
        if p == "/pull":
            slot = safe_slot(body.get("slot", ""))
            pull = body.get("pull", "")
            if body.get("error"):
                return self.send_json(200, {"ok": False, "error": body.get("error")})
            ok = start_ffmpeg(slot, pull)
            return self.send_json(200, {"ok": bool(ok)})
        if p == "/result":
            return self.send_json(200, {"ok": True})
        return self.send_json(404, {"ok": False})


def main():
    threading.Thread(target=scheduler, daemon=True).start()
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    srv.daemon_threads = True
    print(f"TantaPool listening :{PORT} mode={mode_for(now_cn())}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
