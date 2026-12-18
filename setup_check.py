#!/usr/bin/env python3
import importlib, os, shutil, subprocess, sys

REQ = ["numpy", "PIL", "scipy", "requests"]
OPT = ["edge_tts", "faster_whisper"]

def main() -> int:
    print("=== Shadow-Puppet Mythology Pro: Setup Check ===")
    missing = []
    if sys.version_info < (3, 10):
        missing.append("Python 3.10+")
    for pkg in REQ:
        try:
            importlib.import_module(pkg)
            print(f"  [OK] {pkg}")
        except ImportError:
            missing.append("pillow" if pkg == "PIL" else pkg)
            print(f"  [MISSING] {pkg}")
    for pkg in OPT:
        try:
            importlib.import_module(pkg)
            print(f"  [OK] {pkg}")
        except ImportError:
            print(f"  [OPTIONAL] {pkg} (pip install {pkg.replace('_', '-')})")
    if shutil.which("ffmpeg"):
        print("  [OK] ffmpeg")
    else:
        missing.append("ffmpeg")
        print("  [MISSING] ffmpeg")
    if missing:
        print("Missing:", ", ".join(missing))
        return 1
    print("All core dependencies ready.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
