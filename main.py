#!/usr/bin/env python3
# Sandbox copy step only; the live sniper runs outside the sandbox.
import os
import shutil
import sys


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(root, "PREDICTED.json")
    if not os.path.isfile(source):
        source = "/bot/PREDICTED.json"
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(target_dir, exist_ok=True)
    shutil.copyfile(source, os.path.join(target_dir, "PREDICTED.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
