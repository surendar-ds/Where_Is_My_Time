from network import streets, points, start,end, edges
from expansion import groups, paths, repairs

def point(n):
    x,y=points[n]
    return f'{(x-0.1)*125:.1f},{(y+.10)*125:.1f}'

def draw():
    s='<svg viewBox="0 0 570 460" role="img" aria-label="Bengaluru street map with seven route alternatives" stroke-linejoin="round" stroke-linecap="round">'
    for small in (True,False):
        d=''.join('M'+' '.join(map(point,nodes)) for kind,nodes in streets if (kind=='residential')==small)
        s+=f'<path d="{d}" fill="none" stroke="#41616a" stroke-width="{0.7 if small else 2}"/>'
    for users,links in groups.items():
        key=''.join(map(str,users))
        d=''.join('M'+point(a)+' '+point(b) for a,b in links)
        color=['#75f1c2','#76c8ff','#ffc364','#ff91c7','#c5a6ff','#fd8769','#e2ec78'][users[0]] if len(users)==1 else '#ffffff'
        s+=f'<path class="flow" data-routes="{key}" d="{d}" fill="none" stroke="{color}"/>'
    d=''.join('M'+point(a)+' '+point(b) for a,b in sorted(repairs) if edges[a,b][3]=='Outer Ring Road')
    s+=f'<path id="repair" d="{d}" stroke="#ff6859" stroke-width="5" stroke-dasharray="3 8" fill="none"/>'
    for node,label in [(start,'BTM Layout'),(end,'Koramangala')]:
        x,y=point(node).split(',')
        s+=f'<g transform="translate({x},{y})"><circle r="9" fill="#fff" stroke="#09262e" stroke-width="4"/><text y="{30 if node==start else -18}" text-anchor="middle" stroke="#10363e" stroke-width="6" paint-order="stroke" fill="white" font-weight="700" font-size="19">{label}</text></g>'
    for i,j in enumerate([55,51,72,14,119,87,90]):
        x,y=point(paths[i][j][0]).split(',')
        s+=f'<g transform="translate({x},{y})"><circle r="14" fill="{["#75f1c2","#76c8ff","#ffc364","#ff91c7","#c5a6ff","#fd8769","#e2ec78"][i]}"/><text y="6" text-anchor="middle" fill="#07262d" font-weight="700" font-size="17">{"ABCDEFG"[i]}</text></g>'
    return s+'</svg>'
