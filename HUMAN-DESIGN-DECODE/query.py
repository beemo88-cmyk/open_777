"""Read-only public NEXUS queries."""
import argparse,json,sqlite3
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('command',choices=['gate','key','summary']);p.add_argument('value',nargs='?');a=p.parse_args()
dbfile=Path(__file__).resolve().parent/'outputs/public-nexus.sqlite3'
with sqlite3.connect(dbfile.as_uri()+'?mode=ro',uri=True) as db:
    db.row_factory=sqlite3.Row
    def rows(sql,*params):return [dict(r) for r in db.execute(sql,params)]
    if a.command=='gate':
        g=int(a.value);out={'gate':rows('SELECT * FROM gate WHERE gate=?',g),'lines':rows('SELECT * FROM line WHERE gate=?',g),'channels':rows('SELECT * FROM channel WHERE a=? OR b=?',g,g),'candidate_777':rows('SELECT * FROM candidate_gate WHERE gate=?',g)}
    elif a.command=='key':
        out={'source':rows('SELECT * FROM taoism_cell WHERE key_label=?',a.value),'candidate_trigrams':rows('SELECT * FROM candidate_trigram WHERE key_label=?',a.value),'candidate_gates':rows('SELECT * FROM candidate_gate WHERE key_label=?',a.value)}
    else:out={t:db.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in ['gate','line','channel','taoism_cell','candidate_trigram','candidate_gate']}
print(json.dumps(out,ensure_ascii=False,indent=2))
