import csv,json,pathlib
p=pathlib.Path(__file__).parent
r=json.load(open(p/'research.json'));d=json.load(open(p/'Cases.json'));E=d['E']
t=json.load(open(p/'thumbnail-sources.json'))
orig=p/'Case tracker original.csv'
if not orig.exists():orig.write_bytes((p/'Case tracker.csv').read_bytes())
current=p/'Case tracker.csv'
base=current if current.exists() else orig
with base.open(encoding='utf-8-sig',newline='') as f: reader=csv.DictReader(f); rows=list(reader); fields=reader.fieldnames
existing={(x['Edition'],x['Case']) for x in rows}
for c in d['C']:
 if (E[c['ed']],c['title']) not in existing:
  preview=t[str(c['ed'])+'|'+c['title']]
  x=dict.fromkeys(fields,'')
  x.update({'Edition':E[c['ed']],'Chapter':c.get('ch',''),'Case':c['title'],'Year':c['year'],'Theme':c['theme'],'Curator pick':'Yes' if c['pick'] else 'No','Current link':preview['source'],'Current link description':preview['title'],'Image wanted':c['image'],'Fact source':c['srcurl']})
  rows.append(x)
for x in rows:
 ed=E.index(x['Edition'])
 if ed<10 and base==current:continue # preserve existing reviewed case notes
 rec=r.get(str(ed)+'|'+x['Case'],r.get(x['Case'],{}))
 g=rec.get('game'); doc=rec.get('doc'); docurl=rec.get('docUrl'); fact=rec.get('fact')
 url=lambda a:'https://www.youtube.com/watch?v='+a[0]
 if g:
  x['Gameplay video']=url(g)
  x['Current link checked']='Matched public title/platform metadata; playback not tested' if x['Current link']==url(g) else 'Alternative selected from matching public metadata; original playback not verified'
 else:x['Current link checked']='Not verified; not displayed as verified'
 if doc:x['Documentary or story video']=url(doc)
 elif docurl:x['Documentary or story video']=docurl
 else:x['Documentary or story video']='Pending'
 if doc or docurl:x['Documentary or story video']+=' | metadata/publisher page checked; playback not tested'
 if not g:x['Gameplay video']='Pending'
 x['Play in browser']='Not tested; omitted' 
 if rec.get('image') and rec.get('imageKind')!='illustration':
  x['Image file']=rec['image'];x['Image licence']=rec['license']+' '+rec['licenseUrl'];x['Image credit']=rec['credit']+' / '+rec.get('imageProvider','Wikimedia Commons')+' '+rec['imageSource']+('; scaled to fit; full photograph displayed' if rec.get('imageFit')=='contain' else '; resized and cropped in display');x['Alt text']=rec['alt']
 elif (preview:=t.get(str(ed)+'|'+x['Case'],{})).get('kind')=='video-preview':
  x['Image file']=preview['poster'];x['Image licence']=preview['rights'];x['Image credit']=preview['credit']+' / YouTube '+preview['source'];x['Alt text']=preview['alt']
  x['Current link checked']='Public video metadata and hosted preview visually reviewed; playback not tested'
  if not doc and not docurl:x['Documentary or story video']=preview['source']+' | Game/brand footage; playback not tested'
 else:raise ValueError('No sourced image for '+x['Case'])
 for k in ['extra','extra2']:
  if rec.get(k) and rec[k] not in x['Fact source'].split(' | '):x['Fact source']+=' | '+rec[k]
 x['Fact check result']=('Source review; further checking required: ' if rec.get('doubt') else 'Core claim reviewed; interpretive wording not rated: ')+fact if fact else 'Fresh review pending; original source retained'
 x['Notes for Matthew']=('PROVISIONAL: longer-term influence not yet established. '+fact if rec.get('doubt') and ed==10 else 'FACTUAL DOUBT: '+fact if rec.get('doubt') else '')+(' | Gameplay is metadata matched only, not watched.' if g else '')+(' | Story is metadata/publisher page checked only, not watched.' if doc or docurl else '')
with (p/'Case tracker.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print('Rows:',len(rows))
for k, test in [('Gameplay',lambda x:x['Gameplay video'].startswith('http')),('Story',lambda x:x['Documentary or story video'].startswith('http')),('Image',lambda x:x['Image file'].startswith('assets/')),('Fact reviewed',lambda x:x['Fact check result'].startswith(('Source review','Core claim'))),('Core claim reviewed',lambda x:x['Fact check result'].startswith('Core claim'))]:print(k, sum(test(x) for x in rows))
