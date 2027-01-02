#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""探他 APK 自动注入：输入原版 APK → 输出注入 Probe 并签名的改包
用法: patch_apk.py <in.apk> <out.apk>
"""
import os
import re
import shutil
import subprocess
import sys

WORK = "/tmp/tanta_patch"
BASE = "/opt/tanta-pool/patch"
KEYSTORE = os.path.join(BASE, "tanta.jks")
KS_PASS = "123456"
PROBE_DEX = os.path.join(BASE, "classes3.dex")  # 预编译好的 Probe dex


def run(cmd, timeout=900, cwd=None):
    p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def main():
    src, dst = sys.argv[1], sys.argv[2]
    if os.path.exists(WORK):
        shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK, exist_ok=True)

    dec = os.path.join(WORK, "dec")
    rc, out = run("apktool d -f -o %s %s" % (dec, src))
    if rc != 0:
        print("apktool d failed:", out[-800:]); return 2

    man = os.path.join(dec, "AndroidManifest.xml")
    xml = open(man, encoding="utf-8", errors="replace").read()

    # 1) 找 application 的 android:name
    m = re.search(r'<application[^>]*android:name="([^"]+)"', xml)
    app_class = m.group(1) if m else None
    if not app_class:
        print("no android:name on <application>"); return 3
    print("app class:", app_class)

    # 从 application 类开始，沿 super 链找带 onCreate 的类
    def find_smali(cls):
        path = cls.replace(".", "/") + ".smali"
        for d in os.listdir(dec):
            if d.startswith("smali") and os.path.isdir(os.path.join(dec, d)):
                p = os.path.join(dec, d, path)
                if os.path.exists(p):
                    return p
        return None

    cls = app_class
    sp = None
    for _ in range(6):
        f = find_smali(cls)
        if not f:
            break
        txt = open(f, encoding="utf-8", errors="replace").read()
        if re.search(r"\.method[^\n]*\bonCreate\([^)]*\)V", txt):
            sp = f
            break
        msup = re.search(r"^\.super\s+L([^;]+);", txt, re.M)
        if not msup:
            break
        cls = msup.group(1).replace("/", ".")
    if not sp:
        print("onCreate not found in class chain of", app_class); return 4

    # 2) 在 onCreate 的 return-void 前插入 Probe.start()
    src_txt = open(sp, encoding="utf-8", errors="replace").read()
    if "Lcom/tanta/probe/Probe;->start()V" in src_txt:
        print("already injected")
    else:
        m2 = re.search(r"(\.method[^\n]*\bonCreate\([^)]*\)V.*?\.end method)", src_txt, re.S)
        if not m2:
            print("onCreate not found in", sp); return 5
        block = m2.group(1)
        idx = block.rfind("return-void")
        if idx < 0:
            print("no return-void in onCreate"); return 6
        new_block = block[:idx] + "    invoke-static {}, Lcom/tanta/probe/Probe;->start()V\n\n    " + block[idx:]
        src_txt = src_txt.replace(block, new_block, 1)
        open(sp, "w", encoding="utf-8").write(src_txt)
        print("injected into", sp, "(class", cls + ")")

    # 3) 放入预编译 classes3.dex
    shutil.copy(PROBE_DEX, os.path.join(dec, "classes3.dex"))

    # 4) 重建
    out_apk = os.path.join(WORK, "unsigned.apk")
    rc, out = run("apktool b -f --use-aapt2 -o %s %s" % (out_apk, dec))
    if rc != 0:
        print("apktool b failed:", out[-800:]); return 7

    aligned = os.path.join(WORK, "aligned.apk")
    rc, out = run("zipalign -p -f 4 %s %s" % (out_apk, aligned))
    if rc != 0:
        print("zipalign failed:", out[-400:]); return 8

    rc, out = run("apksigner sign --ks %s --ks-key-alias tanta --ks-pass pass:%s --key-pass pass:%s --out %s %s"
                  % (KEYSTORE, KS_PASS, KS_PASS, dst, aligned))
    if rc != 0:
        print("sign failed:", out[-400:]); return 9
    rc, out = run("apksigner verify %s" % dst)
    if rc != 0:
        print("verify failed:", out[-400:]); return 10
    print("OK", dst, os.path.getsize(dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
