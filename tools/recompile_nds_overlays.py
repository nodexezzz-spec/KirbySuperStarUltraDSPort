#!/usr/bin/env python3
"""Audit and emit local NDS overlay banks using ndsrecomp.

This is an exploratory pass: each overlay load address is used as an initial
seed, not asserted to be its only or confirmed runtime entry point. Keep ROM-
derived binaries and generated C outside GitHub.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--overlay-dir", type=Path, required=True)
    parser.add_argument("--recompiler", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--emit", action="store_true",
                        help="emit C banks after audit; default is audit-only")
    args = parser.parse_args()
    if not args.manifest.is_file() or not args.recompiler.is_file():
        parser.error("manifest o ejecutable nds_recompile inexistente")

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    args.out.mkdir(parents=True, exist_ok=True)
    rows = []
    for item in manifest["overlays"]:
        binary = args.overlay_dir / item["file"]
        if not binary.is_file():
            raise SystemExit(f"Falta {binary}")
        data = binary.read_bytes()
        digest = hashlib.sha1(data).hexdigest()
        if digest != item["sha1"] or len(data) != item["ram_size"]:
            raise SystemExit(f"Overlay {item['overlay_id']}: hash/tamaño incorrecto")

        oid = int(item["overlay_id"])
        bank = f"kirby_ovl_{oid:03d}"
        work = args.out / f"ovl_{oid:03d}"
        work.mkdir(exist_ok=True)
        config = work / "overlay.toml"
        config.write_text(
            "[program]\n"
            f'name = "Kirby ARM9 overlay {oid}"\n'
            f'id = "{bank}"\n'
            f'load_address = 0x{item["ram_address"]:08X}\n'
            f'size = 0x{item["ram_size"]:08X}\n'
            f'entry_pc = 0x{item["ram_address"]:08X}\n\n'
            "[identity]\n"
            f'sha1 = "{digest}"\n',
            encoding="utf-8",
        )
        command = [str(args.recompiler), "--config", str(config),
                   "--bin", str(binary)]
        if args.emit:
            command += ["--out", str(work), "--bank", bank,
                        "--validate-live-bytes"]
        else:
            command += ["--audit"]
        result = subprocess.run(command, capture_output=True, text=True)
        log = result.stdout + "\n" + result.stderr
        (work / "recompiler.log").write_text(log, encoding="utf-8")
        functions = re.search(
            r"functions=(\\d+) \\(arm=(\\d+) thumb=(\\d+)\\) indirect=(\\d+)", log
        )
        undefined = re.search(
            r"UNDEFINED encodings \\(distinct=(\\d+) arm, (\\d+) thumb\\)", log
        )
        rows.append({
            "overlay": oid,
            "return_code": result.returncode,
            "functions": functions.group(1) if functions else "",
            "arm": functions.group(2) if functions else "",
            "thumb": functions.group(3) if functions else "",
            "indirect": functions.group(4) if functions else "",
            "undefined_arm": undefined.group(1) if undefined else "",
            "undefined_thumb": undefined.group(2) if undefined else "",
            "seed": f'0x{item["ram_address"]:08X}',
            "size": item["ram_size"],
        })
        if result.returncode:
            print(f"ERROR overlay {oid}: consulta {work / 'recompiler.log'}")

    with (args.out / "summary.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    failed = sum(row["return_code"] != 0 for row in rows)
    print(f"Overlays procesados: {len(rows)}; errores: {failed}")
    print(f"Resumen: {args.out / 'summary.csv'}")
    if not args.emit:
        print("Auditoría exploratoria: el seed de carga no confirma todas las entradas reales.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
