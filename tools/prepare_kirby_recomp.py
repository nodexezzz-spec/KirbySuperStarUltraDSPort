#!/usr/bin/env python3
"""Extract and statically recompile the main ARM9/ARM7 images from Kirby USDX.

The ROM and generated C banks stay in the chosen local output directory. This
script does not build an Android runner or claim that the title is playable.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import struct
import subprocess
import sys
from pathlib import Path

EXPECTED_ROM_SHA1 = "ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34"
EXPECTED_GAME_CODE = "YKWP"


def parse_layout(rom: bytes) -> dict:
    if len(rom) < 0x200:
        raise ValueError("ROM demasiado pequeño para una cabecera NDS")
    title = rom[:12].split(b"\0", 1)[0].decode("ascii", "replace").strip()
    game_code = rom[0x0C:0x10].decode("ascii", "replace")
    if game_code != EXPECTED_GAME_CODE:
        raise ValueError(f"Se esperaba el código {EXPECTED_GAME_CODE}, recibido {game_code}")

    sections = {}
    for name, offset in (("arm9", 0x20), ("arm7", 0x30)):
        rom_offset, entry, load, size = struct.unpack_from("<IIII", rom, offset)
        if size == 0 or rom_offset > len(rom) or size > len(rom) - rom_offset:
            raise ValueError(f"La sección {name.upper()} está fuera de la ROM")
        if entry < load or entry >= load + size:
            raise ValueError(f"El punto de entrada {name.upper()} no está dentro de su imagen")
        sections[name] = {
            "rom_offset": rom_offset, "entry": entry, "load": load, "size": size,
            "sha1": hashlib.sha1(rom[rom_offset:rom_offset + size]).hexdigest(),
        }

    overlay_offset, overlay_size = struct.unpack_from("<II", rom, 0x50)
    if overlay_size % 32 != 0:
        raise ValueError("La tabla de overlays ARM9 no tiene tamaño múltiplo de 32")
    if overlay_offset > len(rom) or overlay_size > len(rom) - overlay_offset:
        raise ValueError("La tabla de overlays ARM9 está fuera de la ROM")
    return {
        "title": title, "game_code": game_code,
        "rom_sha1": hashlib.sha1(rom).hexdigest(),
        "sections": sections, "arm9_overlay_count": overlay_size // 32,
    }


def make_config(name: str, bank_id: str, section: dict) -> str:
    return (
        "[program]\n"
        f'name = "{name}"\n'
        f'id = "{bank_id}"\n'
        f'load_address = 0x{section["load"]:08X}\n'
        f'size = 0x{section["size"]:08X}\n'
        f'entry_pc = 0x{section["entry"]:08X}\n\n'
        "[identity]\n"
        f'sha1 = "{section["sha1"]}"\n\n'
        "[[entry_point]]\n"
        f'addr = 0x{section["entry"]:08X}\n'
        'mode = "arm"\n'
        f'name = "{bank_id}_entry"\n'
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, help="ROM NDS local")
    parser.add_argument("--recompiler", type=Path, required=True,
                        help="ruta al ejecutable nds_recompile v0.6.12")
    parser.add_argument("--out", type=Path, required=True,
                        help="directorio local para imágenes y bancos generados")
    parser.add_argument("--audit-only", action="store_true",
                        help="audita ARM9/ARM7 sin emitir código C")
    parser.add_argument("--skip-reloc-scan", action="store_true",
                        help="desactiva el escaneo de copias de código; solo para pruebas rápidas")
    args = parser.parse_args()

    if not args.rom.is_file():
        parser.error(f"no existe la ROM: {args.rom}")
    if not args.recompiler.is_file():
        parser.error(f"no existe nds_recompile: {args.recompiler}")

    rom = args.rom.read_bytes()
    layout = parse_layout(rom)
    if layout["rom_sha1"] != EXPECTED_ROM_SHA1:
        raise SystemExit(
            "SHA-1 de ROM distinto al objetivo europeo probado. "
            f"Esperado {EXPECTED_ROM_SHA1}, recibido {layout['rom_sha1']}"
        )

    args.out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    if args.skip_reloc_scan:
        env["NDSRECOMP_NO_RELOC_SCAN"] = "1"

    print(f'ROM: {layout["title"]} ({layout["game_code"]})')
    print(f'SHA-1 ROM verificado: {layout["rom_sha1"]}')
    print(f'Overlays ARM9 en tabla: {layout["arm9_overlay_count"]} '
          "(no incluidos en estos dos bancos)")

    for name in ("arm9", "arm7"):
        section = layout["sections"][name]
        image = rom[section["rom_offset"]:section["rom_offset"] + section["size"]]
        binary_path = args.out / f"kirby_{name}.bin"
        config_path = args.out / f"kirby_{name}.toml"
        output_path = args.out / f"generated_{name}"
        binary_path.write_bytes(image)
        config_path.write_text(
            make_config(f"Kirby Super Star Ultra {name.upper()}",
                        f"kirby_{name}", section), encoding="utf-8"
        )
        print(f'{name.upper()}: load=0x{section["load"]:08X}, '
              f'entry=0x{section["entry"]:08X}, size={section["size"]}, '
              f'SHA-1={section["sha1"]}')

        command = [str(args.recompiler), "--config", str(config_path),
                   "--bin", str(binary_path)]
        if args.audit_only:
            command.append("--audit")
        else:
            output_path.mkdir(exist_ok=True)
            command += ["--out", str(output_path), "--bank", f"kirby_{name}",
                        "--validate-live-bytes"]
        subprocess.run(command, check=True, env=env)

    if not args.audit_only:
        print("Bancos ARM9/ARM7 emitidos localmente. Aún falta analizar los overlays "
              "e integrar el runtime Android.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
