"""Independent Python reconstruction; system-specific symbolic rules, not psychology."""
import math,re,json
from pathlib import Path
from datetime import datetime,timezone,timedelta
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parent
S=ROOT/'source'
MANDALA=(S/'src/calc/mandala.js').read_text()
BODY=(S/'src/hd/bodygraph.js').read_text()
WHEEL=tuple(map(int,re.findall(r'\d+',re.search(r'const iching_map = \[([\s\S]*?)\]',MANDALA)[1])))
GATE_CENTER={int(k):v for k,v in re.findall(r"(\d+): '(\w+)'",re.search(r'const GATE_CENTER = \{([\s\S]*?)\}',BODY)[1])}
CHANNELS=tuple((int(a),int(b)) for a,b in re.findall(r'\[(\d+), (\d+)\]',re.search(r'const CHANNEL_GATE_PAIRS = \[([\s\S]*?)\];',BODY)[1]))
CENTERS=tuple(re.findall(r"'(\w+)'",re.search(r'const CENTERS = \[([\s\S]*?)\]',BODY)[1]))
MOTORS={'sacral','heart','solarplexus','root'}
WIDTH=360/64; OFFSET=WIDTH*(5+2/6-1/36-1/216+3/1080)
def angle_diff(a,b): return (a-b+180)%360-180
def map_longitude(lon, legacy=False):
    if not math.isfinite(lon): raise ValueError('longitude must be finite')
    f=((lon%360+OFFSET)/WIDTH)%64
    i=int(f); rem=f-i; line=int(rem*6)+1
    frac=rem*6-(line-1)
    color=1 if legacy else min(6,int(frac*6)+1)
    return {'gate':WHEEL[i],'line':line,'color':color}
def midpoint(a,b):
    d=angle_diff(b,a)
    if math.isclose(abs(d),180,abs_tol=1e-12,rel_tol=0):
        # Two equally short arcs: preserve both, in canonical numeric order.
        return {'longitude':None,'alternatives':sorted([(a+90)%360,(a-90)%360]),'ambiguous':True}
    lon=(a+d/2)%360
    return {'longitude':lon,**map_longitude(lon),'ambiguous':False}
def midpoint_matrix(points):
    n=len(points); matrix=[[None]*n for _ in range(n)];pairs=[]
    for i in range(n):
        for j in range(i+1,n):
            m=midpoint(points[i]['longitude'],points[j]['longitude'])
            matrix[i][j]=matrix[j][i]=m
            pairs.append({'a':points[i]['key'],'b':points[j]['key'],**m})
    return {'points':points,'pairs':pairs,'matrix':matrix}
def graph(gates):
    channels=[p for p in CHANNELS if set(p)<=set(gates)]
    adj={}
    for a,b in channels:
        x,y=GATE_CENTER[a],GATE_CENTER[b]
        adj.setdefault(x,set()).add(y);adj.setdefault(y,set()).add(x)
    def reachable(start):
        visited=set(); todo=list(start)
        while todo:
            x=todo.pop()
            if x in visited:continue
            visited.add(x);todo.extend(adj.get(x,set())-visited)
        return visited
    groups=[];seen=set()
    for x in CENTERS:
        if x in adj and x not in seen:
            group=reachable([x]);groups.append([c for c in CENTERS if c in group]);seen|=group
    connected='throat' in reachable(MOTORS&adj.keys())
    sacral='sacral' in adj
    typ='Reflector' if not adj else ('Manifesting Generator' if connected else 'Generator') if sacral else ('Manifestor' if connected else 'Projector')
    authority=next((label for c,label in [('solarplexus','Emotional'),('sacral','Sacral'),('spleen','Splenic'),('heart','Ego')] if c in adj),None)
    if not authority:authority='Lunar' if not adj else 'Self-Projected' if 'g' in adj and 'throat' in reachable(['g']) else 'Mental'
    return {'activated_gates':sorted(set(gates)), 'channels':[list(p) for p in channels],'defined_centers':[c for c in CENTERS if c in adj],'open_centers':[c for c in CENTERS if c not in adj],'groups':groups,'definition':['none','single','split','triple split','quadruple split'][len(groups)],'type':typ,'authority':authority}
def local_to_utc(date,time,zone):
    """Return earlier valid instant for overlap; reject nonexistent wall times."""
    local=datetime.fromisoformat(date+'T'+time);tz=ZoneInfo(zone)
    valid=sorted({local.replace(tzinfo=tz,fold=f).astimezone(timezone.utc) for f in (0,1) if local.replace(tzinfo=tz,fold=f).astimezone(timezone.utc).astimezone(tz).replace(tzinfo=None)==local})
    if not valid:raise ValueError('nonexistent local time')
    return valid[0],len(valid)>1
def julian_day(utc):
    if utc.tzinfo is None:raise ValueError('aware datetime required')
    return utc.timestamp()/86400+2440587.5
def approx_sun(jd):
    """Low-order solar longitude exercise; not a production ephemeris."""
    t=(jd-2451545.0)/36525
    L=280.46646+36000.76983*t+0.0003032*t*t
    M=math.radians((357.52911+35999.05029*t-0.0001537*t*t)%360)
    C=(1.914602-0.004817*t-0.000014*t*t)*math.sin(M)+(0.019993-0.000101*t)*math.sin(2*M)+0.000289*math.sin(3*M)
    return (L+C-0.00569-0.00478*math.sin(math.radians(125.04-1934.136*t)))%360
def previous_solar_arc(jd,arc=88):
    if not 0<arc<180:raise ValueError('arc must be between 0 and 180')
    target=(approx_sun(jd)-arc)%360; hi=jd;lo=jd-1
    while angle_diff(approx_sun(lo),target)>0:lo-=1
    for _ in range(55):
        mid=(lo+hi)/2
        if angle_diff(approx_sun(mid),target)>0:hi=mid
        else:lo=mid
    return (lo+hi)/2
def fixture_points():
    raw=json.loads((S/'test/fixtures/reference-brussels-1992.json').read_text())
    allowed={'Sun':'sun','Earth':'earth','Moon':'moon','true Node':'north_node','south Node':'south_node','Mercury':'mercury','Venus':'venus','Mars':'mars','Jupiter':'jupiter','Saturn':'saturn','Uranus':'uranus','Neptune':'neptune','Pluto':'pluto'}
    points=[]
    for stream,placements in raw['raw']['placements'].items():
        for p in placements:
            body=p['planet']['name']
            if body not in allowed:continue
            lon=p['planet']['position']['location'];v=str(p['value']).split('.')
            points.append({'key':stream[0]+'_'+allowed[body],'stream':stream,'longitude':lon,'reference_gate':int(v[0]),'reference_line':int(v[1]),**map_longitude(lon)})
    return raw['sample'],points
