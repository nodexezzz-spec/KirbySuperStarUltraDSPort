#!/usr/bin/env python3
"""Cross-check ndsrecomp's raw undefined-word histogram against emitted PCs.

The compiler's audit histogram lists byte values, not their addresses. This
tool checks whether those values occur at instruction addresses that the
compiler actually emitted, in the same ARM/Thumb mode. A zero match is
evidence against treating the histogram entry as a decoded instruction, but
is not a proof that every unclassified byte is data.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
from pathlib import Path

UNDEFINED_RE = re.compile(r'^\s*(ARM|THUMB)\s+0x([0-9A-Fa-f]+)\s+x(\d+)\s*)
INSTRUCTION_RE = re.compile(
    r'/\*\s*([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s+([AT])\s+([^*]+?)\s*\*/'
)


def parse_undefined(log: str) -> list[tuple[str, int, int]]:
    found = []
    active = False
    for line in log.splitlines():
        if 'UNDEFINED encodings (' in line:
            active = True
            continue
        if active:
            if line.startswith('['):
                break
            match = UNDEFINED_RE.match(line)
            if match:
                found.append((match.group(1), int(match.group(2), 16), int(match.group(3))))
    return found


def parse_instruction_pcs(generated_dir: Path, overlay_id: int) -> set[tuple[int, str]]:
    folder = generated_dir / f'overlay_{overlay_id:03d}'
    pcs: set[tuple[int, str]] = set()
    if not folder.exists():
        return pcs
    for source in folder.glob('*.c'):
        if source.name.endswith('_dispatch.c'):
            continue
        for match in INSTRUCTION_RE.finditer(source.read_text(errors='replace')):
            pcs.add((int(match.group(1), 16), match.group(3)))
    return pcs


def count_occurrences(blob: bytes, mode: str, value: int, base: int,
                      pcs: set[tuple[int, str]]) -> tuple[int, list[str]]:
    width = 4 if mode == 'ARM' else 2
    alignment = width
    pattern = struct.pack('<I' if width == 4 else '<H', value)
    offsets = [
        offset for offset in range(0, len(blob) - width + 1, alignment)
        if blob[offset:offset + width] == pattern
    ]
    code = 'A' if mode == 'ARM' else 'T'
    matches = [base + offset for offset in offsets if (base + offset, code) in pcs]
    return len(offsets), [f'0x{address:08X}' for address in matches]


def load_manifest(path: Path) -> list[dict]:
    value = json.loads(path.read_text())
    if isinstance(value, list):
        return value
    if isinstance(value, dict) and isinstance(value.get('overlays'), list):
        return value['overlays']
    raise ValueError('Invalid overlay manifest')


def review(overlays: Path, audit_dir: Path, generated_dir: Path) -> dict:
    results = []
    for item in load_manifest(overlays / 'manifest.json'):
        overlay_id = int(item.get('overlay_id', item.get('id')))
        base = int(item.get('ram_address', item.get('ram')))
        blob = (overlays / item['file']).read_bytes()
        log_path = audit_dir / f'overlay_{overlay_id:03d}.log'
        if not log_path.exists():
            log_path = audit_dir / f'overlay_{overlay_id:03d}_crossrefs.log'
        if not log_path.exists():
            results.append({'overlay_id': overlay_id, 'status': 'missing_audit_log'})
            continue
        undefined = parse_undefined(log_path.read_text(errors='replace'))
        pcs = parse_instruction_pcs(generated_dir, overlay_id)
        patterns = []
        for mode, value, reported_count in undefined:
            occurrences, matching_pcs = count_occurrences(blob, mode, value, base, pcs)
            patterns.append({
                'mode': mode,
                'value': f'0x{value:08X}' if mode == 'ARM' else f'0x{value:04X}',
                'reported_count': reported_count,
                'aligned_binary_occurrences': occurrences,
                'matches_at_emitted_instruction_pc': len(matching_pcs),
                'matching_addresses': matching_pcs[:12],
            })
        results.append({
            'overlay_id': overlay_id,
            'status': 'reviewed',
            'emitted_instruction_pcs': len(pcs),
            'undefined_patterns': len(patterns),
            'raw_occurrences': sum(x['aligned_binary_occurrences'] for x in patterns),
            'occurrences_at_emitted_instruction_pcs': sum(
                x['matches_at_emitted_instruction_pc'] for x in patterns
            ),
            'patterns': patterns,
        })
    reviewed = [x for x in results if x['status'] == 'reviewed']
    return {
        'overlay_count': len(results),
        'reviewed': len(reviewed),
        'overlays_with_undefined_histograms': sum(bool(x['undefined_patterns']) for x in reviewed),
        'overlays_with_patterns_at_emitted_instruction_pcs': sum(
            bool(x['occurrences_at_emitted_instruction_pcs']) for x in reviewed
        ),
        'raw_occurrences': sum(x['raw_occurrences'] for x in reviewed),
        'occurrences_at_emitted_instruction_pcs': sum(
            x['occurrences_at_emitted_instruction_pcs'] for x in reviewed
        ),
        'results': results,
        'limitations': [
            'The audit histogram has no source addresses; this tool searches aligned raw bytes.',
            'No match at an emitted PC does not prove all unmatched bytes are data.',
            'Generated function boundaries and ARM/Thumb mode assignments may themselves be incomplete.',
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--overlays', type=Path, required=True)
    parser.add_argument('--audit-dir', type=Path, required=True)
    parser.add_argument('--generated', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    report = review(args.overlays, args.audit_dir, args.generated)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + '\n')
    print(
        f"Reviewed {report['reviewed']}/{report['overlay_count']} overlays; "
        f"{report['overlays_with_undefined_histograms']} have raw undefined histograms; "
        f"{report['occurrences_at_emitted_instruction_pcs']} raw occurrences match "
        "an emitted instruction PC."
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
)
INSTRUCTION_RE = re.compile(
    r'/\\*\\s*([0-9A-Fa-f]{8})\\s+([0-9A-Fa-f]{8})\\s+([AT])\\s+([^*]+?)\\s*\\*/'
)


def parse_undefined(log: str) -> list[tuple[str, int, int]]:
    found = []
    active = False
    for line in log.splitlines():
        if 'UNDEFINED encodings (' in line:
            active = True
            continue
        if active:
            if line.startswith('['):
                break
            match = UNDEFINED_RE.match(line)
            if match:
                found.append((match.group(1), int(match.group(2), 16), int(match.group(3))))
    return found


def parse_instruction_pcs(generated_dir: Path, overlay_id: int) -> set[tuple[int, str]]:
    folder = generated_dir / f'overlay_{overlay_id:03d}'
    pcs: set[tuple[int, str]] = set()
    if not folder.exists():
        return pcs
    for source in folder.glob('*.c'):
        if source.name.endswith('_dispatch.c'):
            continue
        for match in INSTRUCTION_RE.finditer(source.read_text(errors='replace')):
            pcs.add((int(match.group(1), 16), match.group(3)))
    return pcs


def count_occurrences(blob: bytes, mode: str, value: int, base: int,
                      pcs: set[tuple[int, str]]) -> tuple[int, list[str]]:
    width = 4 if mode == 'ARM' else 2
    alignment = width
    pattern = struct.pack('<I' if width == 4 else '<H', value)
    offsets = [
        offset for offset in range(0, len(blob) - width + 1, alignment)
        if blob[offset:offset + width] == pattern
    ]
    code = 'A' if mode == 'ARM' else 'T'
    matches = [base + offset for offset in offsets if (base + offset, code) in pcs]
    return len(offsets), [f'0x{address:08X}' for address in matches]


def load_manifest(path: Path) -> list[dict]:
    value = json.loads(path.read_text())
    if isinstance(value, list):
        return value
    if isinstance(value, dict) and isinstance(value.get('overlays'), list):
        return value['overlays']
    raise ValueError('Invalid overlay manifest')


def review(overlays: Path, audit_dir: Path, generated_dir: Path) -> dict:
    results = []
    for item in load_manifest(overlays / 'manifest.json'):
        overlay_id = int(item.get('overlay_id', item.get('id')))
        base = int(item.get('ram_address', item.get('ram')))
        blob = (overlays / item['file']).read_bytes()
        log_path = audit_dir / f'overlay_{overlay_id:03d}.log'
        if not log_path.exists():
            log_path = audit_dir / f'overlay_{overlay_id:03d}_crossrefs.log'
        if not log_path.exists():
            results.append({'overlay_id': overlay_id, 'status': 'missing_audit_log'})
            continue
        undefined = parse_undefined(log_path.read_text(errors='replace'))
        pcs = parse_instruction_pcs(generated_dir, overlay_id)
        patterns = []
        for mode, value, reported_count in undefined:
            occurrences, matching_pcs = count_occurrences(blob, mode, value, base, pcs)
            patterns.append({
                'mode': mode,
                'value': f'0x{value:08X}' if mode == 'ARM' else f'0x{value:04X}',
                'reported_count': reported_count,
                'aligned_binary_occurrences': occurrences,
                'matches_at_emitted_instruction_pc': len(matching_pcs),
                'matching_addresses': matching_pcs[:12],
            })
        results.append({
            'overlay_id': overlay_id,
            'status': 'reviewed',
            'emitted_instruction_pcs': len(pcs),
            'undefined_patterns': len(patterns),
            'raw_occurrences': sum(x['aligned_binary_occurrences'] for x in patterns),
            'occurrences_at_emitted_instruction_pcs': sum(
                x['matches_at_emitted_instruction_pc'] for x in patterns
            ),
            'patterns': patterns,
        })
    reviewed = [x for x in results if x['status'] == 'reviewed']
    return {
        'overlay_count': len(results),
        'reviewed': len(reviewed),
        'overlays_with_undefined_histograms': sum(bool(x['undefined_patterns']) for x in reviewed),
        'overlays_with_patterns_at_emitted_instruction_pcs': sum(
            bool(x['occurrences_at_emitted_instruction_pcs']) for x in reviewed
        ),
        'raw_occurrences': sum(x['raw_occurrences'] for x in reviewed),
        'occurrences_at_emitted_instruction_pcs': sum(
            x['occurrences_at_emitted_instruction_pcs'] for x in reviewed
        ),
        'results': results,
        'limitations': [
            'The audit histogram has no source addresses; this tool searches aligned raw bytes.',
            'No match at an emitted PC does not prove all unmatched bytes are data.',
            'Generated function boundaries and ARM/Thumb mode assignments may themselves be incomplete.',
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--overlays', type=Path, required=True)
    parser.add_argument('--audit-dir', type=Path, required=True)
    parser.add_argument('--generated', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    report = review(args.overlays, args.audit_dir, args.generated)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + '\\n')
    print(
        f"Reviewed {report['reviewed']}/{report['overlay_count']} overlays; "
        f"{report['overlays_with_undefined_histograms']} have raw undefined histograms; "
        f"{report['occurrences_at_emitted_instruction_pcs']} raw occurrences match "
        "an emitted instruction PC."
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
