#!/usr/bin/env python3
"""Read-only Nintendo DS ROM header inspector.

This tool reports structural metadata only. It does not extract, modify, decrypt,
or redistribute game code or assets.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]

def inspect(path: Path) -> dict:
    size = path.stat().st_size
    with path.open("rb") as f:
        header = f.read(0x200)
    if len(header) < 0x160:
        raise ValueError("El archivo es demasiado pequeño para una cabecera NDS válida")

    title = header[0:12].split(b"\0", 1)[0].decode("ascii", "replace").strip()
    game_code = header[0x0C:0x10].decode("ascii", "replace")
    maker = header[0x10:0x12].decode("ascii", "replace")
    arm9 = {"rom_offset": u32(header, 0x20), "entry": u32(header, 0x24),
            "load": u32(header, 0x28), "size": u32(header, 0x2C)}
    arm7 = {"rom_offset": u32(header, 0x30), "entry": u32(header, 0x34),
            "load": u32(header, 0x38), "size": u32(header, 0x3C)}
    for name, section in (("ARM9", arm9), ("ARM7", arm7)):
        start, length = section["rom_offset"], section["size"]
        section["range_valid"] = start <= size and length <= size - start
        if not section["range_valid"]:
            raise ValueError(f"La sección {name} apunta fuera del archivo")
    return {
        "file": path.name, "size_bytes": size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "title": title, "game_code": game_code, "maker_code": maker,
        "arm9": arm9, "arm7": arm7,
        "header_crc16": struct.unpack_from("<H", header, 0x15E)[0],
        "note": "Metadatos únicamente; no se han extraído recursos ni código."
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = inspect(args.rom)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for key, value in result.items():
            print(f"{key}: {value}")

if __name__ == "__main__":
    main()
