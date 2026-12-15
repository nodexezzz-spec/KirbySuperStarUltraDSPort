#!/usr/bin/env python3
"""Audit ARM9 overlays from the verified Kirby ROM using main-image pointer seeds.

ROM-derived binaries, configs, logs and reports stay in a local output directory.
This is a candidate-discovery pass, not proof that every seed is executable code.
"""
import argparse
import hashlib
import json
import re
import struct
import subprocess
from pathlib import Path

EXPECTED_ROM_SHA1 = "ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--recompiler", type=Path, required=True)
    parser.add_argument("--overlays", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    rom = args.rom.read_bytes()
    digest = hashlib.sha1(rom).hexdigest()
    if digest != EXPECTED_ROM_SHA1:
        raise SystemExit(f"ROM SHA-1 incorrecto: {digest}")

    main_off, _entry, _load, main_size = struct.unpack_from("<IIII", rom, 0x20)
    main_image = rom[main_off:main_off + main_size]
    manifest = json.loads((args.overlays / "manifest.json").read_text())
    args.out.mkdir(parents=True, exist_ok=True)
    results = []

    for overlay in manifest["overlays"]:
        load = overlay["ram_address"]
        end = load + overlay["ram_size"]
        seeds = set()
        for offset in range(0, len(main_image) - 3, 4):
            value = struct.unpack_from("<I", main_image, offset)[0]
            if load <= (value & ~1) < end:
                seeds.add(value)
        seeds = sorted(seeds)
        row = {
            "overlay_id": overlay["overlay_id"],
            "size": overlay["ram_size"],
            "load": load,
            "sha1": overlay["sha1"],
            "seed_count": len(seeds),
            "seeds": [f"0x{seed:08x}" for seed in seeds],
        }
        if not seeds:
            row["status"] = "no_main_image_pointer_seed"
            results.append(row)
            continue

        config = [
            "[program]",
            f'name = "Kirby overlay {overlay["overlay_id"]}"',
            f'id = "kirby_ovl_{overlay["overlay_id"]}"',
            f"load_address = 0x{load:08X}",
            f'size = 0x{overlay["ram_size"]:08X}',
            f"entry_pc = 0x{seeds[0] & ~1:08X}",
            "",
            "[identity]",
            f'sha1 = "{overlay["sha1"]}"',
            "",
        ]
        for index, seed in enumerate(seeds):
            config += [
                "[[entry_point]]",
                f"addr = 0x{seed & ~1:08X}",
                f'mode = "{"thumb" if seed & 1 else "arm"}"',
                f'name = "main_ptr_{index}"',
                "",
            ]

        config_path = args.out / f'overlay_{overlay["overlay_id"]:03}.toml'
        config_path.write_text("\n".join(config), encoding="utf-8")
        log_path = args.out / f'overlay_{overlay["overlay_id"]:03}.log'
        binary_path = args.overlays / overlay["file"]
        process = subprocess.run(
            [
                str(args.recompiler), "--config", str(config_path),
                "--bin", str(binary_path), "--audit",
            ],
            capture_output=True, text=True,
        )
        log = process.stdout + "\n" + process.stderr
        log_path.write_text(log, encoding="utf-8")
        row["returncode"] = process.returncode

        patterns = {
            "functions": r"functions=(\d+) \(arm=(\d+) thumb=(\d+)\)",
            "indirect": r"indirect=(\d+)",
            "instructions": r"decoded (\d+) instructions",
            "undefined": r"UNDEFINED encodings \(distinct=(\d+) arm, (\d+) thumb\)",
        }
        for key, pattern in patterns.items():
            match = re.search(pattern, log)
            if match:
                values = [int(value) for value in match.groups()]
                row[key] = values if len(values) > 1 else values[0]
        row["audit_ok"] = process.returncode == 0 and "UNDEFINED encodings" in log
        row["log"] = log_path.name
        results.append(row)
        print(
            f'{overlay["overlay_id"]:3}: seeds={len(seeds):3} '
            f'functions={row.get("functions")} instructions={row.get("instructions")} '
            f'rc={process.returncode}',
            flush=True,
        )

    report = {
        "rom_sha1": digest,
        "overlay_count": len(results),
        "audited": sum(item.get("returncode") == 0 for item in results),
        "with_seeds": sum(item["seed_count"] > 0 for item in results),
        "results": results,
    }
    report_path = args.out / "report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Informe: {report_path}")


if __name__ == "__main__":
    main()
