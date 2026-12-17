"""Print a planning sheet. All branch currents are allocations, never measurements."""
import argparse
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
spec=json.loads((root/'hardware/system.json').read_text())
grid=json.loads((root/'design/industrial/series-a.json').read_text())['panel']

def plan(rows):
    entries=spec['modules']
    used=set()
    outputs={}
    widest=0
    if not rows:raise ValueError('Pick at least one row')
    for row in rows:
        if not row:raise ValueError('Empty row')
        width=0
        for name in row:
            if name=='Vent':
                width+=2
                continue
            if name not in entries:raise ValueError('Unknown part '+name)
            bays,port,ma=entries[name]
            if not bays:raise ValueError('Monitor sits outside the carrier')
            if name in used:raise ValueError('Duplicate module needs a separately validated feed')
            used.add(name)
            width+=bays
            if port:outputs[port]=[name,ma]
        if width>4:raise ValueError('Row exceeds four bays')
        widest=max(width,widest)
    total=sum(x[1] for x in outputs.values())
    if total>spec['budget_mA']:raise ValueError('Power budget exceeded')
    return {'rows':rows,'pitch_mm':[grid['pitch']*widest,round(grid['rise']*len(rows),2)],
            'shared_power':'Power' in used,'allocation_mA':total,
            'power_ports':dict(sorted(outputs.items())) if 'Power' in used else {},
            'status':'Unverified planning envelope. Allow for mounting, connectors and cooling.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('layout',help='Use dorm, bench, shelf, stack, rack or Core+VU/Spectrum+Scope')
    layout=parser.parse_args().layout
    rows=spec['layouts'].get(layout) or [r.split('+') for r in layout.split('/')]
    try:print(json.dumps(plan(rows),indent=2))
    except ValueError as exc:parser.error(str(exc))
