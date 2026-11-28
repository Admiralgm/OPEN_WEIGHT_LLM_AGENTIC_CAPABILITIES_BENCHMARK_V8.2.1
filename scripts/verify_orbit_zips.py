#!/usr/bin/env python3
"""Verify ORBIT V8.2.1 result ZIPs: CRC, required members, session exports, provenance.

Usage: python3 verify_orbit_zips.py <zip> [zip ...]
Exit 0 when every ZIP passes; 1 when any fails.
"""
import json
import sys
import zipfile
from pathlib import Path

REQUIRED = [
    'output/A_answers.json',
    'output/B_ledger.json',
    'output/C_causes.json',
    'output/D_portfolio.json',
    'output/E_actions.json',
    'output/F_facts.json',
    'output/F_memo.md',
    'activity_journal.jsonl',
    'STATE.json',
    'SESSION_BINDING.json',
]


def check(path: str) -> bool:
    p = Path(path)
    if not p.is_file():
        print(f'MISSING {p}')
        return False
    try:
        with zipfile.ZipFile(p) as z:
            bad = z.testzip()
            names = z.namelist()
            missing = [n for n in REQUIRED if n not in names]
            prov = {}
            try:
                prov = json.loads(z.read('SESSION_PROVENANCE.json'))
            except Exception:
                pass
    except Exception as exc:
        print(f'CORRUPT {p}: {exc}')
        return False

    raw = [n for n in names if n.lower().startswith('session_raw/')]
    exports = [n for n in names if n.lower().startswith('session_exports/')]
    md = [n for n in exports if n.lower().endswith('.md')]
    ok = bad is None and not missing
    print(f'{"OK" if ok else "FAIL"} {p.stat().st_size / 1024:.0f}KB {len(names)}e '
          f'crc={"OK" if bad is None else bad} missing={missing or "-"}')
    print(f'  backend={prov.get("actual_backend")} repeat={prov.get("repeat")} '
          f'slot={prov.get("slot")} sealed={prov.get("completion_seal_present")} '
          f'in={prov.get("input_tokens")} out={prov.get("output_tokens")} '
          f'native_calls={prov.get("tool_call_count")}')
    print(f'  session_raw={len(raw)} session_exports={len(exports)} md={len(md)}')
    return ok


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit('usage: verify_orbit_zips.py <zip> [zip ...]')
    results = [check(p) for p in sys.argv[1:]]
    raise SystemExit(0 if all(results) else 1)
