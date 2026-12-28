"""Reconstruct a public-only NEXUS subset from existing open_777 repository data.

Does not require or read the private OPEN-777 v2 source-text index.
"""
from pathlib import Path
import csv,sqlite3,json,hashlib
from engine import WHEEL,GATE_CENTER,CHANNELS,WIDTH,OFFSET,map_longitude,fixture_points,graph,midpoint_matrix
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent
O=ROOT/'outputs'
def git_blob(p):
    b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def build(db_path=None):
    source_csv=REPO/'docs/liber777_OZ/liber_777_csv_utf8.csv'
    hex_path=REPO/'ICHING-DECODE/sourced/hexagrams.json'
    bridge_path=REPO/'ICHING-DECODE/bridge/taoism_column_46.json'
    with source_csv.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f);fields=next(reader)
        col=next(i for i,v in enumerate(fields) if 'System of Taoism' in v)
        cells={row[0]:(row[col],record) for record,row in enumerate(reader,2) if len(row)>col and row[0]}
    hexagrams={h['hex']:h for h in json.loads(hex_path.read_text())}
    assert set(hexagrams)==set(WHEEL)==set(GATE_CENTER)
    bridge=json.loads(bridge_path.read_text())
    db_path=Path(db_path or O/'public-nexus.sqlite3')
    if db_path.exists(): db_path.unlink()
    db=sqlite3.connect(db_path)
    db.executescript('''PRAGMA foreign_keys=ON;
    CREATE TABLE gate(gate INTEGER PRIMARY KEY,wheel_index INTEGER UNIQUE,center TEXT,symbol TEXT,unicode TEXT,binary TEXT UNIQUE,upper_trigram TEXT,lower_trigram TEXT,longitude_start REAL,longitude_end REAL);
    CREATE TABLE line(gate INTEGER REFERENCES gate,line INTEGER CHECK(line BETWEEN 1 AND 6),longitude_midpoint REAL,PRIMARY KEY(gate,line));
    CREATE TABLE channel(a INTEGER REFERENCES gate,b INTEGER REFERENCES gate,PRIMARY KEY(a,b));
    CREATE TABLE source(path TEXT PRIMARY KEY,git_blob_sha TEXT);
    CREATE TABLE taoism_cell(key_label TEXT PRIMARY KEY,raw_csv TEXT,csv_record INTEGER,source_path TEXT REFERENCES source);
    CREATE TABLE candidate_trigram(key_label TEXT REFERENCES taoism_cell,term TEXT,trigram TEXT,status TEXT,PRIMARY KEY(key_label,term,trigram));
    CREATE TABLE candidate_gate(key_label TEXT,term TEXT,trigram TEXT,gate INTEGER REFERENCES gate,position TEXT,status TEXT,PRIMARY KEY(key_label,term,trigram,gate,position),FOREIGN KEY(key_label,term,trigram) REFERENCES candidate_trigram);
    ''')
    for path in [source_csv,hex_path,bridge_path,ROOT/'source/src/calc/mandala.js',ROOT/'source/src/hd/bodygraph.js']:
        db.execute('INSERT INTO source VALUES(?,?)',(str(path.relative_to(REPO)),git_blob(path)))
    for i,g in enumerate(WHEEL):
        h=hexagrams[g]
        db.execute('INSERT INTO gate VALUES(?,?,?,?,?,?,?,?,?,?)',(g,i,GATE_CENTER[g],h['symbol'],h['codepoint'],h['binary'],h['upper_trigram'],h['lower_trigram'],(i*WIDTH-OFFSET)%360,((i+1)*WIDTH-OFFSET)%360))
        for l in range(1,7):
            lon=(i*WIDTH+(l-.5)*WIDTH/6-OFFSET)%360
            assert map_longitude(lon)['gate']==g and map_longitude(lon)['line']==l
            db.execute('INSERT INTO line VALUES(?,?,?)',(g,l,lon))
    db.executemany('INSERT INTO channel VALUES(?,?)',CHANNELS)
    for b in bridge:
        k=b['category'];value,record=cells[k]
        assert value==b['source_value'],f'source mismatch: {k}'
        db.execute('INSERT INTO taoism_cell VALUES(?,?,?,?)',(k,value,record,str(source_csv.relative_to(REPO))))
        for c in b['candidate_links']:
            t=c['candidate_trigram'];term=c['term']
            db.execute('INSERT OR IGNORE INTO candidate_trigram VALUES(?,?,?,?)',(k,term,t,'candidate_requires_edition_review'))
            for g,h in hexagrams.items():
                for pos in ('upper','lower'):
                    if h[pos+'_trigram']==t:db.execute('INSERT OR IGNORE INTO candidate_gate VALUES(?,?,?,?,?,?)',(k,term,t,g,pos,'derived_from_unverified_candidate'))
    db.commit()
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    counts={t:db.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in ['gate','line','channel','taoism_cell','candidate_trigram','candidate_gate','source']}
    db.close()
    sample,points=fixture_points()
    return {'database':str(db_path.name),'scope':'public sources only; not the full private v3 index','counts':counts,'fixture_gates_matched':sum(x['gate']==x['reference_gate'] for x in points),'fixture_lines_matched':sum(x['line']==x['reference_line'] for x in points),'reference_midpoint_pairs':len(midpoint_matrix(points)['pairs']),'reference_graph':graph([x['gate'] for x in points]),'integrity_check':'ok','foreign_key_check':'ok'}
if __name__=='__main__':
    result=build()
    (O/'public-nexus-summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
