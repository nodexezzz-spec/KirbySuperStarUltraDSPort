#!/usr/bin/env python3
"""Find and audit ARM9 overlay entry-point candidates for Kirby USDX.

The scan reports raw aligned-word references as *candidates*, not proven
function pointers. ROM-derived binaries, configs, logs and generated C stay
in the caller's local output directory.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import subprocess
from pathlib import Path

EXPECTED_ROM_SHA1 = "ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34"


def normalize_manifest(value: object) -> tuple[str | None, list[dict]]:
    if isinstance(value, list):
        return None, value
    if not isinstance(value, dict) or not isinstance(value.get("overlays"), list):
        raise ValueError("Manifiesto de overlays inválido")
    return value.get("rom_sha1"), value["overlays"]


def fields(item: dict) -> tuple[int, int, int, str, str]:
    oid = int(item.get("overlay_id", item.get("id")))
    address = int(item.get("ram_address", item.get("ram")))
    size = int(item.get("ram_size", item.get("size")))
    filename = str(item["file"])
    digest = str(item["sha1"]).lower()
    return oid, address, size, filename, digest


def pointer_seeds(data: bytes, low: int, high: int) -> set[int]:
    """Return aligned 32-bit words whose ARM/Thumb pointer targets this range."""
    found: set[int] = set()
    for offset in range(0, len(data) - 3, 4):
        value = struct.unpack_from("<I", data, offset)[0]
        if low <= (value & ~1) < high:
            found.add(value)
    return found


def make_config(oid: int, address: int, size: int, digest: str,
                seeds: list[int], source: str) -> str:
    lines = [
        "[program]",
        f'name = "Kirby ARM9 overlay {oid} ({source} pointer candidates)"',
        f'id = "kirby_ovl_{oid:03d}"',
        f"load_address = 0x{address:08X}",
        f"size = 0x{size:08X}",
        f"entry_pc = 0x{seeds[0] & ~1:08X}",
        "",
        "[identity]",
        f'sha1 = "{digest}"',
        "",
    ]
    for index, value in enumerate(seeds):
        lines += [
            "[[entry_point]]",
            f"addr = 0x{value & ~1:08X}",
            f'mode = "{"thumb" if value & 1 else "arm"}"',
            f'name = "pointer_candidate_{index}"',
            "",
        ]
    return "\n".join(lines)


def audit_all(recompiler: Path, overlay_dir: Path, main_arm9: Path,
              output: Path) -> dict:
    manifest_path = overlay_dir / "manifest.json"
    manifest_rom_sha, items = normalize_manifest(json.loads(manifest_path.read_text()))
    if manifest_rom_sha and manifest_rom_sha != EXPECTED_ROM_SHA1:
        raise ValueError(f"SHA-1 de ROM incorrecto en manifiesto: {manifest_rom_sha}")
    output.mkdir(parents=True, exist_ok=True)

    binaries: list[tuple[dict, int, int, int, str, str, bytes]] = []
    for item in items:
        oid, address, size, filename, digest = fields(item)
        binary = (overlay_dir / filename).read_bytes()
        if len(binary) != size:
            raise ValueError(f"Overlay {oid}: tamaño {len(binary)} != {size}")
        actual = hashlib.sha1(binary).hexdigest()
        if actual != digest:
            raise ValueError(f"Overlay {oid}: SHA-1 incorrecto ({actual})")
        binaries.append((item, oid, address, size, filename, digest, binary))

    main = main_arm9.read_bytes()
    rows = []
    for item, oid, address, size, filename, digest, binary in binaries:
        high = address + size
        main_seeds = pointer_seeds(main, address, high)
        cross_refs: set[int] = set()
        if not main_seeds:
            for other, other_id, _other_address, _other_size, _other_file, _other_hash, other_binary in binaries:
                if other_id != oid:
                    cross_refs.update(pointer_seeds(other_binary, address, high))

        if not any(binary):
            rows.append({
                "overlay_id": oid, "status": "zero_filled_data",
                "size": size, "sha1": digest,
                "main_pointer_candidates": len(main_seeds),
                "cross_overlay_pointer_candidates": len(cross_refs),
            })
            print(f"{oid:3}: zero-filled data ({size} bytes)", flush=True)
            continue

        source = "arm9" if main_seeds else "cross-overlay"
        seeds = sorted(main_seeds or cross_refs)
        if not seeds:
            rows.append({
                "overlay_id": oid, "status": "no_pointer_candidates",
                "size": size, "sha1": digest,
            })
            print(f"{oid:3}: no pointer candidates", flush=True)
            continue

        config = output / f"overlay_{oid:03d}.toml"
        config.write_text(make_config(oid, address, size, digest, seeds, source))
        log_path = output / f"overlay_{oid:03d}.log"
        result = subprocess.run(
            [str(recompiler), "--config", str(config), "--bin",
             str(overlay_dir / filename), "--audit"],
            capture_output=True, text=True, check=False,
        )
        log = result.stdout + "\n" + result.stderr
        log_path.write_text(log)
        function_match = re.search(
            r"functions=(\d+) \(arm=(\d+) thumb=(\d+)\)", log
        )
        instruction_match = re.search(r"decoded (\d+) instructions", log)
        undefined_match = re.search(
            r"UNDEFINED encodings \(distinct=(\d+) arm, (\d+) thumb\)", log
        )
        functions = [int(x) for x in function_match.groups()] if function_match else None
        undefined = [int(x) for x in undefined_match.groups()] if undefined_match else None
        status = "audit_failed" if result.returncode else (
            "audited_with_undefined" if undefined and any(undefined) else "audited_clean"
        )
        row = {
            "overlay_id": oid, "status": status, "source": source,
            "size": size, "sha1": digest,
            "main_pointer_candidates": len(main_seeds),
            "cross_overlay_pointer_candidates": len(cross_refs),
            "used_pointer_candidates": len(seeds),
            "functions": functions,
            "instructions": int(instruction_match.group(1)) if instruction_match else None,
            "undefined_encodings_arm_thumb": undefined,
            "returncode": result.returncode, "log": log_path.name,
        }
        rows.append(row)
        print(
            f"{oid:3}: {status}; candidates={len(seeds)}; "
            f"functions={functions}; instructions={row['instructions']}",
            flush=True,
        )

    report = {
        "rom_sha1": EXPECTED_ROM_SHA1,
        "overlay_count": len(rows),
        "audited": sum(r["status"].startswith("audited_") for r in rows),
        "clean_audits": sum(r["status"] == "audited_clean" for r in rows),
        "with_undefined_encodings": sum(
            r["status"] == "audited_with_undefined" for r in rows
        ),
        "zero_filled_data": sum(r["status"] == "zero_filled_data" for r in rows),
        "results": rows,
        "limitations": [
            "Aligned-word references are candidates, not proof of function pointers.",
            "A successful audit does not prove gameplay correctness.",
            "Undefined ARM/Thumb encodings require further investigation.",
        ],
    }
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recompiler", type=Path, required=True)
    parser.add_argument("--overlays", type=Path, required=True)
    parser.add_argument("--main-arm9", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = audit_all(args.recompiler, args.overlays, args.main_arm9, args.out)
    print(
        f"Resumen: {report['audited']}/{report['overlay_count']} auditados; "
        f"{report['clean_audits']} limpios; "
        f"{report['with_undefined_encodings']} con instrucciones indefinidas; "
        f"{report['zero_filled_data']} bloques de datos vacíos."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, TypeError, struct.error) as error:
        raise SystemExit(f"ERROR: {error}")
