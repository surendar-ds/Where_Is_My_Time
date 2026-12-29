"""Rebuild the offline demo. Python 3.10+, standard library only."""
import json
from pathlib import Path
from drawing import draw
from planner import plan

root=Path(__file__).resolve().parent
def generate():
    from benchmark import batch
    from concurrent.futures import ProcessPoolExecutor
    cases={}
    with ProcessPoolExecutor(max_workers=4) as pool:
        for group in pool.map(batch,range(1200,3001,200)):
            cases.update(group)
    (root/'cases.json').write_text(json.dumps(cases,separators=(',',':')))
def render():
    s=(root/'template.html').read_text(encoding='utf8')
    data=(root/'cases.json').read_text()
    (root/'TrafficPlanner.html').write_text(s.replace('<!--MAP-->',draw()).replace('/*CASES*/',data),encoding='utf8')
if __name__=='__main__':
    generate()
    render()
