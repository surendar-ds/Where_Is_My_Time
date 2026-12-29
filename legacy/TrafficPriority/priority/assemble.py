from pathlib import Path
def read(name): return Path(name).read_text(encoding='utf8')
html=read('head').replace('Commute simulator','Priority simulator')+read('ui').replace('<!--MAP-->',read('map').replace('Coordinated car counts by route, schematic only','Simulated flow on routes A, B and C')).replace('/*CASES*/',read('cases.json')).replace('/*ENGINE*/',read('priority.js'))
Path('EmergencyPlanner.html').write_text(html,encoding='utf8')
