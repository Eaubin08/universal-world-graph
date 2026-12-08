import sqlite3,json
p='artifacts/v0.25/uwg_v025_candidate.sqlite3'
c=sqlite3.connect('file:'+p+'?mode=ro',uri=True)
print('candidate_integrity='+c.execute('pragma integrity_check').fetchone()[0])
print('counts='+json.dumps({'nodes':c.execute('select count(*) from nodes').fetchone()[0],'edges':c.execute('select count(*) from edges').fetchone()[0]}))
c.close()
