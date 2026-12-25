#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Locate LiveContainer data root and guest app containers without hardcoding UUIDs.

Detection:
  * mount root has Data/Application/*/LCContainerInfo.plist
  * and either LC-AutoPiP.log / LCAutoClick.log / Tweaks marker exists
The emulator container is the one whose LCContainerInfo.plist appIdentifier is
com.imxieyi.andarium.

Usage:
  python3 find_livecontainer.py
  python3 find_livecontainer.py --json
  python3 find_livecontainer.py --emulator
"""
import argparse
import json
import os
import plistlib
import sys

MOUNTS = os.environ.get("MINIS_MOUNTS", "/var/minis/mounts")
MARKERS = ("LC-AutoPiP.log", "LCAutoClick.log", "Tweaks")
EMULATOR_ID = "com.imxieyi.andarium"


def scan():
    found = []
    if not os.path.isdir(MOUNTS):
        return found
    for name in sorted(os.listdir(MOUNTS)):
        root = os.path.join(MOUNTS, name)
        data = os.path.join(root, "Data", "Application")
        if not os.path.isdir(data):
            continue
        guests = []
        for cname in sorted(os.listdir(data)):
            info_path = os.path.join(data, cname, "LCContainerInfo.plist")
            if not os.path.isfile(info_path):
                continue
            info = {}
            try:
                with open(info_path, "rb") as fh:
                    info = plistlib.load(fh)
            except Exception:
                pass
            guests.append({
                "container": cname,
                "path": os.path.join(data, cname),
                "appIdentifier": info.get("appIdentifier", ""),
                "name": info.get("name", cname),
            })
        if not guests:
            continue
        marker_hits = [m for m in MARKERS if os.path.exists(os.path.join(root, m))]
        if not marker_hits:
            continue
        found.append({
            "livecontainer_root": root,
            "markers": marker_hits,
            "guests": guests,
            "emulator": next((g for g in guests if g["appIdentifier"] == EMULATOR_ID), None),
        })
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="raw JSON output")
    ap.add_argument("--emulator", action="store_true", help="print emulator container path only")
    args = ap.parse_args()
    results = scan()
    if args.emulator:
        for r in results:
            if r["emulator"]:
                print(r["emulator"]["path"])
                return 0
        return 1
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0
    if not results:
        print("No LiveContainer mount found under", MOUNTS, file=sys.stderr)
        return 1
    for r in results:
        print("LiveContainer root:", r["livecontainer_root"])
        print("  markers:", ", ".join(r["markers"]))
        for g in r["guests"]:
            tag = "  <-- EMULATOR" if g["appIdentifier"] == EMULATOR_ID else ""
            print(f"  {g['container']}  {g['appIdentifier']}{tag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
