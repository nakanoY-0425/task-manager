import json,sys
d=json.load(open(sys.argv[1])); d=d.get('data',d); doc=d['doc']; o=[]
for l in doc['comps'][0]['layers']:
    ob=l.get('object',{})
    if ob.get('type')=='text':
        r=ob['runs'][0]; o.append(dict(id=l['id'],text=''.join(q['text'] for q in ob['runs']),size=r['size'],color=r['fill']['color'],x=ob['x'],y=ob['y'],w=[e['width'] for e in l['effects'] if e['type']=='stroke'][0]))
json.dump(o,open(sys.argv[2],'w'),ensure_ascii=False)
