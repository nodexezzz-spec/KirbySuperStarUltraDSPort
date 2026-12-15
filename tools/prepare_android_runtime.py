#!/usr/bin/env python3
"""Prepare the pinned ndsrecomp desktop runner as a linkable Android runtime archive.

This is a narrow, checked patch against ndsrecomp v0.6.12. It does not modify
any ROM-derived files or claim that a title has been booted.
"""
from pathlib import Path
import argparse

def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return text.replace(old, new, 1)

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ndsrecomp-dir", required=True, type=Path)
    args = parser.parse_args()
    root = args.ndsrecomp_dir.resolve()
    cmake = root / "runner/CMakeLists.txt"
    overlay = root / "runner/src/live_overlay.cpp"
    if not cmake.is_file() or not overlay.is_file():
        raise SystemExit("Expected ndsrecomp v0.6.12 runner sources were not found")

    c = cmake.read_text()
    c = replace_once(c, "add_executable(nds_runner\\n",
                     "add_library(nds_runner STATIC\\n",
                     "convert desktop executable into static runtime library")
    c = replace_once(c, "    src/main.cpp\\n", "",
                     "exclude desktop command-line entry point")
    cmake.write_text(c)

    s = overlay.read_text()
    s = replace_once(s, "#elif defined(__linux__)\\n    const int log = ::open(result.log_path.c_str(),",
                     "#elif defined(__linux__) && !defined(__ANDROID__)\\n    const int log = ::open(result.log_path.c_str(),",
                     "disable desktop subprocess launcher on Android")
    overlay.write_text(s)

    generated = root / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    for bank in ("arm9_bios", "arm9_bios_dispatch", "arm7_bios",
                 "arm7_bios_dispatch", "freebios_arm9",
                 "freebios_arm9_dispatch", "freebios_arm7",
                 "freebios_arm7_dispatch"):
        (generated / f"{bank}.c").write_text(
            "/* compile-only placeholder; no BIOS or game code */\\n")
    print("Prepared ndsrecomp v0.6.12 as nds_runner static library.")
    print("BIOS placeholders are compile-only; no ROM-derived banks are included.")

if __name__ == "__main__":
    main()
