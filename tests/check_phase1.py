from pathlib import Path
import csv,re,hashlib
root=Path(__file__).resolve().parents[1]
assert hashlib.sha256((root/'docs/MASTER.md').read_bytes()).hexdigest()=='ee37fee9d5f8e464ac61861c4d3479e773c49f6b8f36f6e21ce3fa139208e5e9'
assert [int(i) for i in re.findall(r'^\|(\d+) ',(root/'docs/COMPARISON.md').read_text(encoding='utf8'),re.M)]==list(range(1,20))
rows=list(csv.DictReader((root/'baseline/results.csv').open()))
assert len(rows)==10 and all(int(r['slower'])==0 for r in rows)
assert [int(r['share']) for r in rows[-5:]]==[1,5,10,30,50]
assert [int(r['buses_moved']) for r in rows[:3]]==[2,0,3]
assert (root/'docs/ARCHITECTURE.md').read_text(encoding='utf8').count('```mermaid')==2
print('PASS: master identity, 19 requirements, 10 V6 scenarios, adoption, bus findings, diagram presence')
