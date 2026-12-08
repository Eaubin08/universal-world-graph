import sqlite3,json
c=sqlite3.connect('artifacts/v0.26/uwg_v026_candidate.sqlite3')
for src in ['4360bf02-507d-5905-81c4-e0e0667fd849','97c5eb62-daf6-5d1b-b5cf-a69385a70c2d']:
 print('\n',src)
 for row in c.execute("select n.payload from nodes n join edges e on e.target=n.id where e.source=? and e.predicate='SOURCE_FOR' and n.kind='mathematical_expression' limit 40",(src,)):
  x=json.loads(row[0]); print(x.get('id'),{k:x.get(k) for k in ('label','expression','formula','content','symbolic_expression','epistemic_status','source_locator')})
