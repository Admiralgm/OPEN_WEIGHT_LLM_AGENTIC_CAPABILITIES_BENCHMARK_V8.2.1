#!/usr/bin/env python3
"""Render ORBIT V8.2.1 execution prompts and a lane queue TSV.

Usage:
  python3 make_orbit_prompts.py --out CAMPAIGN_DIR --slot A --repeat R02 \
      --job CASE_02:mimo-v2.6-flash --job CASE_02:glm-5.3-flash ...

Writes <idx>_<model>_<case>.md and queue.tsv with rows
<idx>\t<case>\t<model>\t<absolute prompt path>.
"""
import argparse
import os
from pathlib import Path

BASE = Path(os.path.expanduser('~/Downloads/DATA_REPOSITORY/NEWBENCHMARK7/ORBIT_V821_CMUX_MANUAL'))
TEMPLATE = BASE / 'EXECUTION_PROMPT_TEMPLATE.md'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--slot', required=True, choices=('A', 'B', 'C'))
    ap.add_argument('--repeat', default='R01')
    ap.add_argument('--job', action='append', required=True,
                    help='CASE_0x:model-slug (repeat for each queued run, in order)')
    a = ap.parse_args()

    out = Path(a.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    tpl = TEMPLATE.read_text()
    old = '--slot A --case CASE_01 --repeat R01'
    rows = []

    for idx, spec in enumerate(a.job, 1):
        case, sep, model = spec.partition(':')
        if not sep or case not in ('CASE_01', 'CASE_02', 'CASE_03') or not model:
            raise SystemExit(f'bad --job {spec!r}; expected CASE_0x:model-slug')
        new = f'--slot {a.slot} --case {case} --repeat {a.repeat}'
        text = tpl.replace(old, new)
        if new not in text:
            raise SystemExit('template substitution failed; update EXECUTION_PROMPT_TEMPLATE.md or this script')
        p = out / f'{idx}_{model}_{case}.md'
        p.write_text(text)
        rows.append(f'{idx}\t{case}\t{model}\t{p}')

    (out / 'queue.tsv').write_text('\n'.join(rows) + '\n')
    for r in rows:
        print(r)
    print(f'PROMPTS_OK {len(rows)}')


if __name__ == '__main__':
    main()
