#!/usr/bin/env python3
"""Emit local C banks for overlays with candidate seeds from the audit pass.

Generated banks contain code derived from a commercial ROM. Keep all output
local; this script never commits or uploads ROM-derived files.
"""
import argparse
import json
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recompiler", type=Path, required=True)
    parser.add_argument("--overlays", type=Path, required=True)
    parser.add_argument("--configs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((args.overlays / "manifest.json").read_text())
    summary = []

    for overlay in manifest["overlays"]:
        config = args.configs / f'overlay_{overlay["overlay_id"]:03}.toml'
        if not config.exists():
            summary.append({"id": overlay["overlay_id"], "status": "no_seed_config"})
            continue

        output = args.out / f'overlay_{overlay["overlay_id"]:03}'
        output.mkdir(exist_ok=True)
        command = [
            str(args.recompiler), "--config", str(config),
            "--bin", str(args.overlays / overlay["file"]),
            "--out", str(output), "--bank", "--shards", "8",
            f'kirby_arm9_ovl_{overlay["overlay_id"]:03}',
            "--validate-live-bytes",
        ]
        process = subprocess.run(command, capture_output=True, text=True)
        log = process.stdout + "\n" + process.stderr
        (output / "build.log").write_text(log, encoding="utf-8")
        item = {
            "id": overlay["overlay_id"],
            "returncode": process.returncode,
            "status": "emitted" if process.returncode == 0 else "failed",
            "log": f'overlay_{overlay["overlay_id"]:03}/build.log',
        }
        for pattern, key in (("*.c", "c_bytes"), ("*.h", "h_bytes")):
            item[key] = sum(path.stat().st_size for path in output.glob(pattern))
        summary.append(item)
        print(
            f'{overlay["overlay_id"]:3}: {item["status"]} '
            f'C={item["c_bytes"]:,} bytes',
            flush=True,
        )

    path = args.out / "summary.json"
    path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(
        f'Emitidos: {sum(item["status"] == "emitted" for item in summary)}; '
        f'fallidos: {sum(item["status"] == "failed" for item in summary)}; '
        f'sin semillas: {sum(item["status"] == "no_seed_config" for item in summary)}'
    )


if __name__ == "__main__":
    main()
