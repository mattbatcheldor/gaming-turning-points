import csv,json,pathlib
p=pathlib.Path(__file__).parent
r=json.load(open(p/'research.json'));d=json.load(open(p/'Cases.json'));E=d['E']
orig=p/'Case tracker original.csv'
if not orig.exists():orig.write_bytes((p/'Case tracker.csv').read_bytes())
with orig.open(encoding='utf-8-sig',newline='') as f: reader=csv.DictReader(f); rows=list(reader); fields=reader.fieldnames
for x in rows:
 ed=E.index(x['Edition']); rec=r.get(str(ed)+'|'+x['Case'],r.get(x['Case'],{}))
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
 if rec.get('image'):
  if rec.get('imageKind')=='illustration':
   x['Image file']=rec['image']+' | cell '+str(rec['tile']+1)+' of '+str(rec.get('grid',4)**2);x['Image licence']='Original AI-assisted editorial illustration created for Gaming Turning Points';x['Image credit']='AI-assisted editorial illustration; not a historical photograph or game screenshot';x['Alt text']=rec['alt']
  else:
   x['Image file']=rec['image'];x['Image licence']=rec['license']+' '+rec['licenseUrl'];x['Image credit']=rec['credit']+' / '+rec.get('imageProvider','Wikimedia Commons')+' '+rec['imageSource']+('; scaled to fit; full photograph displayed' if rec.get('imageFit')=='contain' else '; resized and cropped in display');x['Alt text']=rec['alt']
 else:x['Image file']='Pending licensed image or original editorial illustration'
 for k in ['extra','extra2']:
  if rec.get(k):x['Fact source']+=' | '+rec[k]
 x['Fact check result']=('Source review; further checking required: ' if rec.get('doubt') else 'Core claim reviewed; interpretive wording not rated: ')+fact if fact else 'Fresh review pending; original source retained'
 x['Notes for Matthew']=('FACTUAL DOUBT: '+fact if rec.get('doubt') else '')+(' | Gameplay is metadata matched only, not watched.' if g else '')+(' | Story is metadata/publisher page checked only, not watched.' if doc or docurl else '')
with (p/'Case tracker.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print('Rows:',len(rows))
for k, test in [('Gameplay',lambda x:x['Gameplay video'].startswith('http')),('Story',lambda x:x['Documentary or story video'].startswith('http')),('Image',lambda x:x['Image file'].startswith('assets/')),('Fact reviewed',lambda x:x['Fact check result'].startswith(('Source review','Core claim'))),('Core claim reviewed',lambda x:x['Fact check result'].startswith('Core claim'))]:print(k, sum(test(x) for x in rows))
