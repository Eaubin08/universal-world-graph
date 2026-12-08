import json
p=json.load(open('artifacts/v0.25/STRUCTURAL_EXERCISES.json',encoding='utf-8'))
print('math attempt statuses',[(x['status'],x['candidate_expression']) for x in p['math_parse']['attempts']])
print('answer status',[(x['question'],x['status'],len(x['evidence'])) for x in p['answers']])
print('source structure rel counts',[(k,len(v['structure']['nodes']),len(v['structure']['edges'])) for k,v in p['structures'].items()])
