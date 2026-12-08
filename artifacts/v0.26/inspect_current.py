import sqlite3,json,collections
c=sqlite3.connect('artifacts/v0.26/uwg_v026_candidate.sqlite3')
for src in ['73873f0e-5fe2-58ea-9212-7dd2894c32e4','48b72272-baeb-539b-a368-39090cfa7f23','06fd9122-87cc-5dc1-9f6d-77948d74aa2b','4360bf02-507d-5905-81c4-e0e0667fd849']:
 print('\nSOURCE',src)
 rows=[json.loads(r[0]) for r in c.execute("select n.payload from nodes n join edges e on e.target=n.id where e.source=? and e.predicate='SOURCE_FOR'",(src,))]
 props=[x for x in rows if x.get('subject_concept_id') and x.get('object_concept_id')]
 print('linked',len(rows),'complete_arg',len(props),'by pred',collections.Counter(x.get('predicate') for x in props).most_common(15))
 for x in props[:15]: print(x.get('subject'),'|',x.get('predicate'),'|',x.get('object_value'),'|',x.get('parse_status'),x.get('source_locator'))
