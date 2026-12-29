import os,json,csv,html,re,collections,pathlib
ROOT=pathlib.Path(__file__).parent
D=json.load(open(ROOT/'Cases.json'))
R=json.load(open(ROOT/'research.json'))
HERO_IMAGES=json.load(open(ROOT/'hero-images.json'))
THUMBNAILS=json.load(open(ROOT/'thumbnail-sources.json'))
E=D['E']; C=D['C']; THEMES=['Breakthrough','Money','Edge','Rivalry','Hidden gem','Fame','Failure']
T_DESC={'Breakthrough':'A new possibility for players or creators.','Money':'A change in how games make or cost money.','Edge':'The design or technical advantage that mattered.','Rivalry':'Competition between games, platforms or people.','Hidden gem':'An overlooked idea worth revisiting.','Fame':'Recognition, reputation and cultural resonance.','Failure':'The lessons of a missed opportunity.'}

CURATOR_QUOTES=[
  "I love discovering how simple ideas laid the foundations for the games we play today.",
  "There's something special about arcade gaming. A simple idea, a few minutes of play and the desire to have just one more go.",
  "What fascinates me about this era is how quickly the possibilities of home gaming expanded.",
  "I used to buy gaming magazines and type the code into my BBC Micro. Playing games was only half the fun.",
  "I loved my Game Boy. Nintendo showed how much enjoyment you could get from something so simple.",
  "What I admire about Sega is its willingness to do things differently.",
  "PC gaming fascinates me because it has always left so much room for experimentation.",
  "From Metal Gear Solid to Bishi Bashi Special, I love how different gaming experiences could exist on the same console.",
  "For me, one of the most interesting changes was how gaming became a shared online experience.",
  "I'm fascinated by how gaming became part of everyday life, reaching people who might never have bought a console.",
  "It makes sense to include some of the most current, famous, significant games of the last 10 years."
]
INDEX_QUOTE="I grew up with video games and have been fascinated by their evolution ever since."
WORDS={1:'One',2:'Two',3:'Three',4:'Four',5:'Five',6:'Six',7:'Seven'}
def esc(a): return html.escape(str(a),quote=True)
def slug(a): return re.sub(r'[^a-z0-9]+','-',a.lower()).strip('-')
def href(ed): return './' if ed==0 else f'edition-{ed+1:02d}/'
def video(p): return 'https://www.youtube.com/watch?v='+p[0]
def key(c):return str(c['ed'])+'|'+c['title']
for i,c in enumerate(sorted(C,key=lambda c:(c['ed'],c['year'],c['title'].casefold())),1): c.update(id=f"case-{i:03d}-{slug(c['title'])}",number=i)
def getr(c): return R.get(key(c),R.get(c['title'],{}))
assert all((getr(c).get('image') and getr(c).get('imageKind')!='illustration') or THUMBNAILS.get(key(c),{}).get('kind')=='video-preview' for c in C), 'Archive must use sourced images only'
def source_links(c):
 r=getr(c); a=[]
 if c['srcurl']:a.append((c['srcurl'],r.get('sourceLabel','Source supplied with original case')))
 for k in ['extra','extra2']:
  if r.get(k):a.append((r[k],'Additional historical source'))
 return a
def case_url(c,prefix,edition):return '#'+c['id'] if edition is None or c['ed']==edition else prefix+href(c['ed'])+'#'+c['id']
def media(c,prefix,small=False):
 r=getr(c)
 t=THUMBNAILS.get(key(c)) if small or not r.get("image") else None
 if t and t['kind']=='video-preview':
  fb=t.get('fallback',r)
  if not fb.get('image'):
   return f'<img class="game-preview" src="{esc(t["poster"])}" alt="{esc(t["alt"])}" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.onerror=null;this.hidden=true;this.nextElementSibling.hidden=false"><span class="preview-fallback" hidden>Preview unavailable — source link below</span>'
  return f'<img class="game-preview" src="{esc(t["poster"])}" alt="{esc(t["alt"])}" loading="lazy" decoding="async" referrerpolicy="no-referrer" data-fallback="{prefix}{esc(fb["image"])}" data-fallback-alt="{esc(fb["alt"])}" onerror="this.onerror=null;this.src=this.dataset.fallback;this.alt=this.dataset.fallbackAlt;this.className=&quot;archive-contained&quot;">'
 if t and t['kind']=='licensed-photo':
  return f'<img class="archive-contained" src="{prefix}{esc(t["image"])}" alt="{esc(t["alt"])}" loading="lazy" decoding="async">'
 if r.get('image'):
  m=r['image']; alt=r['alt']
  fit=' class="archive-contained"' if r.get("imageFit")=="contain" else ''
  return f'<img{fit} src="{prefix}{esc(m)}" alt="{esc(alt)}" loading="lazy" decoding="async">'
 raise ValueError(f'No sourced image for {key(c)}')
def links(c,r):
 a=[]
 if r.get('game'):a.append(f'<a href="{esc(video(r["game"]))}" rel="noopener" target="_blank">Gameplay: {esc(r["game"][1])}</a>')
 t=THUMBNAILS.get(key(c))
 if t and t['kind']=='video-preview' and (not r.get('game') or t['videoId']!=r['game'][0]):
  a.append(f'<a href="{esc(t["source"])}" rel="noopener" target="_blank">Game or brand footage: {esc(t["title"])}</a>')
 if r.get('doc'):a.append(f'<a href="{esc(video(r["doc"]))}" rel="noopener" target="_blank">Story: {esc(r["doc"][1])}</a>')
 if r.get('docUrl'):a.append(f'<a href="{esc(r["docUrl"])}" rel="noopener" target="_blank">Story: {esc(r["docCredit"])}</a>')
 if r.get('play'):a.append(f'<a href="{esc(r["play"])}" rel="noopener" target="_blank">Play in browser</a>')
 if not a:return ''
 return '<ul class="sources">'+''.join('<li>'+item+'</li>' for item in a)+'</ul>'
def credit(r,cls='image-credit'):
 if not r.get('image'):return ''
 return f'<p class="{cls}">{esc(r.get("imageType","Photograph"))}: {esc(r.get("alt",""))}. <a href="{esc(r["imageSource"])}">{esc(r["credit"])} / {esc(r.get("imageProvider","Wikimedia Commons"))}</a> · <a href="{esc(r["licenseUrl"])}">{esc(r["license"])}</a>. {"Scaled to fit; full photograph displayed." if r.get("imageFit")=="contain" else "Resized and cropped in display."}</p>'
def thumbnail_credit(c,cls='image-credit'):
 r=getr(c); t=THUMBNAILS.get(key(c))
 if not t:return credit(r,cls)
 if t['kind']=='licensed-photo':
  return f'<p class="{cls}">Photograph: {esc(t["alt"])}. <a href="{esc(t["source"])}">{esc(t["credit"])} / Wikimedia Commons</a> · <a href="{esc(t["licenseUrl"])}">{esc(t["rights"])}</a>.</p>'
 fb=t.get('fallback')
 if not fb and not r.get('image'):
  return f'<p class="{cls}">Game or brand video preview: <a href="{esc(t["source"])}" target="_blank" rel="noopener">{esc(t["title"])}</a> · {esc(t["credit"])} / YouTube. Provider-hosted preview; rights remain with their holders. No independent image reuse licence is claimed.</p>'
 fallback=(f'<a href="{esc(fb["source"])}">{esc(fb["credit"])} / Wikimedia Commons</a> · <a href="{esc(fb["licenseUrl"])}">{esc(fb["rights"])}</a>' if fb else f'<a href="{esc(r["imageSource"])}">{esc(r["credit"])} / {esc(r.get("imageProvider","Wikimedia Commons"))}</a> · <a href="{esc(r["licenseUrl"])}">{esc(r["license"])}</a>')
 return f'<p class="{cls}">Video preview: <a href="{esc(t["source"])}" target="_blank" rel="noopener">{esc(t["title"])}</a> · {esc(t["credit"])} / YouTube. Provider-hosted preview; rights remain with their holders. If unavailable, archival photograph: {fallback}.</p>'
def card(c,prefix,edition):
 r=getr(c); watch=links(c,r); wh='<h3>Watch and play</h3>' if watch else ''
 rows=''.join(f'<h3>{esc(k)}</h3><p>{esc(v)}</p>' for k,v in c['rows'])
 mem=f'<aside class="memory"><h3>Curator memory</h3><p>{esc(c["memory"])}</p></aside>' if c.get('memory') else ''
 ss=''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a></li>' for u,t in source_links(c))
 pick=' · Curator pick' if c['pick'] else ''
 return f'''<details class="case" id="{c['id']}" data-theme="{esc(c['theme'])}" data-edition="{c['ed']}" data-pick="{int(c['pick'])}" data-year="{c['year']}"><summary><span class="case-number small">{c['number']:03d}</span><span class="case-thumbnail">{media(c,prefix,small=True)}</span><span class="case-heading"><span class="case-brand small">{esc(E[c['ed']])}{pick}</span><span class="case-title">{esc(c['title'])}</span><span class="case-hook">{esc(c['hook'])}</span></span><span class="metric-cell"><span class="row-metric">{c['year']}</span><span class="row-label small">{esc(c['theme'])}</span></span><span class="toggle" aria-hidden="true"></span></summary><div class="case-inner"><div>{rows}{mem}<aside class="memory take"><h3>The lesson</h3><p>{esc(c['lesson'])}</p></aside></div><div class="proof"><h3>Sources</h3><ul class="sources">{ss}</ul><div class="creative-record">{wh}{watch}{thumbnail_credit(c)}</div></div></div></details>'''
def timeline(cases):
 lo=min(c['year'] for c in cases);hi=max(c['year'] for c in cases);span=max(1,hi-lo)
 years=collections.Counter();dots=[]
 for c in sorted(cases,key=lambda c:c['year']):
  y=years[c['year']];years[c['year']]+=1
  dots.append(f'<a class="dot" href="#{c["id"]}" data-id="{c["id"]}" style="--x:{(c["year"]-lo)/span*100:.3f}%;--y:{y}" title="{esc(c["title"])} · {c["year"]}"><span class="sr">{esc(c["title"])}, {c["year"]}</span></a>')
 step=1 if span<=12 else 5 if span<=35 else 10
 ticks=range(((lo+step-1)//step)*step,hi+1,step)
 height=max(6.5, max(years.values())*1.15+2.7)
 return f'<div class="timeline" style="height:{height:.2f}rem" role="group" aria-label="Cases by year, {lo} to {hi}">{"".join(dots)}<div class="axis" aria-hidden="true">'+''.join(f'<span class="tick" style="--x:{(y-lo)/span*100:.3f}%">{y}</span>' for y in ticks)+'</div></div><p class="timeline-key">Select a point to open its case. Each point represents one case.</p>'
def render(edition):
 curator_quote=INDEX_QUOTE if edition is None else CURATOR_QUOTES[edition]
 curator_heading='Why I started this archive' if edition is None else 'A curator’s perspective'
 prefix='./' if edition==0 else '../'
 if edition is None: title='Index'; cases=sorted(C,key=lambda c:(c['ed'],c['year'],c['title']))
 else: title=E[edition];cases=sorted([c for c in C if c['ed']==edition],key=lambda c:(c.get('ch','')!='The early Atari years',c['year'],c['title']))
 counts=collections.Counter(c['theme'] for c in cases);lo=min(c['year'] for c in cases);hi=max(c['year'] for c in cases)
 leading=sorted(counts,key=lambda t:(-counts[t],t))[0]
 def tabs():return ''.join(f'<a href="{prefix}{href(i)}" {"aria-current=page" if i==edition else ""}>{i+1:02d} · {esc(e)}</a>' for i,e in enumerate(E))+f'<a href="{prefix}the-index/" {"aria-current=page" if edition is None else ""}>Index</a>'
 navlabel='Index · All editions' if edition is None else f'Edition {edition+1:02d} of {len(E)} · {title}'
 nav=f'<nav class="edition-bar" aria-label="Editions"><div class="edition-links">{tabs()}</div><details><summary>{esc(navlabel)}</summary><div class="edition-links">{tabs()}</div></details></nav>'
 et=next(c for c in C if c['title'].startswith('E.T.:'))
 feature=et if edition in (0,2,None) else next(c for c in cases if c['title']=='Grand Theft Auto VI') if edition==10 else (next((c for c in cases if c['pick']),cases[0]))
 feature_link=case_url(feature,prefix,edition)
 passage='A much anticipated film tie-in was produced in weeks. Years later, the Alamogordo excavation uncovered what was really buried, along with a lesson about the limits of a famous name.' if feature==et else feature['hook']
 ftitle='The game they buried in the desert.' if feature==et else feature['title']
 hero=HERO_IMAGES.get('index' if edition is None else str(edition))
 feature_class=' feature-art--artifact' if hero and hero.get('fit')=='contain' else ''
 photo=f'<img src="{prefix}{esc(hero["image"])}" alt="{esc(hero["alt"])}" loading="eager" decoding="async">' if hero else media(feature,prefix)
 cap=(thumbnail_credit(feature,'art-credit small') if edition==10 else credit(hero or getr(feature),'art-credit small')).replace('<p ','<figcaption ').replace('</p>','</figcaption>')
 if hero and hero.get('fit')=='contain': cap=cap.replace('Resized and cropped in display.','Scaled to fit; full photograph displayed.')
 opening_video=('<a href="https://www.youtube.com/watch?v=QmrQkQsM9FU" target="_blank" rel="noopener">Watch original E.T. gameplay</a>' if edition==0 else '<a href="https://www.youtube.com/watch?v=NHXK2mKtu20" target="_blank" rel="noopener">Watch WIRED’s excavation report</a>') if feature==et else (f'<a href="{esc(THUMBNAILS[key(feature)]["source"])}" target="_blank" rel="noopener">Watch the official launch trailer</a>' if edition==10 else '')
 bars=''.join(f'<li><span class="ladder-name">{esc(t)}</span><span class="ladder-count"><b>{counts[t]}</b><span class="ladder-bar" style="--n:{max(0,counts[t]/max(counts.values())*10):.3f}"></span></span><span class="ladder-cases">{esc(T_DESC[t])}</span></li>' for t in THEMES if counts[t])
 patterns=''.join(f'<div class="mech"><h3><button class="mech-pick" type="button" data-value="{esc(t)}">{esc(t)}</button></h3><p>{esc(T_DESC[t])}</p><p><strong>{counts[t]}</strong> {"case" if counts[t]==1 else "cases"}</p><ul>'+''.join(f'<li><a href="#{c["id"]}">{esc(c["title"])} <span>{c["year"]}</span></a></li>' for c in [c for c in cases if c['theme']==t][:3])+'</ul></div>' for t in THEMES if counts[t])
 featured=[c for c in cases if getr(c).get('game') or getr(c).get('doc') or getr(c).get('docUrl') or THUMBNAILS.get(key(c),{}).get('kind')=='video-preview']; featured=sorted(featured,key=lambda c:(not c['pick'],c['year']))[:4]
 if edition==10: featured=[next(c for c in cases if c['title']==name) for name in ['Grand Theft Auto VI','Cyberpunk 2077','Elden Ring','Clair Obscur: Expedition 33']]
 screens=''.join(f'<article class="screening"><span class="film-frame">{media(c,prefix,small=True)}</span><div class="film-body"><div class="film-heading"><p class="small">{esc(E[c["ed"]])} / {c["year"]}</p><h3>{esc(c["title"])}</h3></div>{links(c,getr(c))}{thumbnail_credit(c,"screen-credit")}<a href="#{c["id"]}">Read the case</a></div></article>' for c in featured)
 if not screens:screens='<p class="empty">The screening room is awaiting video verification for this edition.</p>'
 filters=''.join(f'<button class="filter" type="button" data-group="theme" data-value="{esc(t)}" aria-pressed="{str(t=="All").lower()}">{esc(t)}</button>' for t in ['All']+[t for t in THEMES if counts[t]])
 ef=''.join(f'<button class="filter" type="button" data-group="edition" data-value="{i}" aria-pressed="false">{esc(e)}</button>' for i,e in enumerate(E))
 filter2=f'<div class="filter-row"><span class="small">Edition</span><button class="filter" data-group="edition" data-value="All" aria-pressed="true" type="button">All</button>{ef}</div>' if edition is None else ''
 groups=[]; last=None
 for c in cases:
  g=E[c['ed']] if edition is None else c.get('ch')
  if g!=last and g:groups.append(f'<h3 class="chapter" data-chapter="{esc(g)}">{esc(g)}</h3>')
  groups.append(card(c,prefix,edition));last=g
 nexted=(edition+1 if edition is not None and edition<len(E)-1 else None); nextlink=prefix+(href(nexted) if nexted is not None else 'the-index/')
 if edition is None: nextlink=prefix+href(0)
 nexttitle=E[nexted] if nexted is not None else ('Before the platforms' if edition is None else 'The complete index')
 games=sum('game' in getr(c) for c in cases);docs=sum(bool(getr(c).get('doc') or getr(c).get('docUrl')) for c in cases);imgs=sum('image' in getr(c) for c in cases);fact=sum('fact' in getr(c) for c in cases)
 title_main='Gaming Turning<br><em>Points.</em>'
 related=''
 if edition==10:
  previous=sorted([c for c in C if c['ed']<10 and c['year']>=2016],key=lambda c:(c['year'],c['title']))
  related='<section class="modern-related"><h2>Modern turning points in earlier editions</h2><p>Explore the connected cases already covered across the platform editions.</p><ul>'+''.join(f'<li><a href="{case_url(c,prefix,edition)}">{esc(c["title"])} <span>({c["year"]})</span></a></li>' for c in previous)+'</ul></section>'
 modern_note='<p>Released 19 November 2026 on PS5 and Xbox Series X|S; Game of the Year at The Game Awards 2026. Long-term impact remains provisional.</p>' if edition==10 else ''
 content=f'''<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="Gaming Turning Points, a curated archive of {len(C)} historical gaming cases across {len(E)} editions."><meta name="theme-color" content="#171914"><title>Gaming Turning Points | {esc(navlabel)}</title><link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}assets/brand-base.css"><link rel="stylesheet" href="{prefix}assets/edition-navigation.css"><link rel="stylesheet" href="{prefix}assets/gaming.css?v=20261229-modern"></head><body id="top">
<a class="skip" href="#archive">Skip to the archive</a><details class="tp-family"><summary>Turning Points archives</summary><ul><li><a href="https://mattbatcheldor.github.io/brand-turning-points/"><strong>Brand</strong></a></li><li><a href="https://mattbatcheldor.github.io/partnership-turning-points/"><strong>Partnership</strong></a></li><li><a href="https://mattbatcheldor.github.io/creator-turning-points/"><strong>Creator</strong></a></li><li><a href="https://mattbatcheldor.github.io/ai-turning-points/"><strong>AI</strong></a></li><li><a href="https://mattbatcheldor.github.io/music-video-turning-points-site/"><strong>Music Video</strong></a></li><li><strong>Gaming</strong> (current)</li><li><a href="https://mattbatcheldor.github.io/film-turning-points/"><strong>Film</strong></a></li></ul></details>
<header class="top"><div class="wrap"><a class="wordmark small" href="{prefix}"><span class="signal" aria-hidden="true"></span> Gaming Turning Points</a><nav class="small" aria-label="Main navigation"><a href="#finding">Finding</a><a href="#screening">Watch</a><a href="#archive">Archive</a><a href="#method">Evidence</a></nav></div></header>{nav}
<main><div class="wrap"><section class="mast" aria-labelledby="mast-title"><div><p class="issue small">The gaming archive / {esc(navlabel)}</p><h1 id="mast-title">{title_main}</h1></div><div class="mast-intro"><h2 class="small">{esc(curator_heading)}</h2><figure class="founder-quote"><img src="{prefix}assets/matthew-batcheldor.webp" width="256" height="256" alt="Matthew Batcheldor"><blockquote><p>“{esc(curator_quote)}”</p></blockquote><figcaption class="founder-byline">Matthew Batcheldor <span>Curator</span></figcaption></figure><p class="founder-context">The moments that changed how we play, platform by platform: what happened, who the rival was, and what it teaches.</p><p class="small">{len(cases)} cases / {lo} to {hi}</p></div></section>
<section class="feature"><figure class="feature-art{feature_class}">{photo}{cap}</figure><div class="feature-copy"><p class="small">Opening story / {esc(feature['title'])} / {feature['year']}</p><h2>{esc(ftitle)}</h2><p>{esc(passage)}</p>{modern_note}<div class="feature-links"><a class="button" href="{feature_link}">Read the case ↓</a>{opening_video}</div></div></section><div class="edition-meta small"><span>{esc(title)} / {len(cases)} cases</span></div>
{related}
<section class="finding" id="finding"><p class="small">01 / The finding</p><h2>{esc(leading)} leads this {'archive' if edition is None else 'edition'}.</h2><div class="finding-grid"><div class="finding-copy"><p>{counts[leading]} of the {len(cases)} cases are classified as {esc(leading.lower())}. The themes show what this collection emphasises, not a measure of commercial success or historical importance.</p></div><ol class="ladder">{bars}</ol></div></section>
<section class="patterns" id="patterns"><div class="section-head"><div><p class="small">02 / The patterns</p><h2>{WORDS[len(counts)]} ways gaming changed</h2></div><p>Choose a theme to filter the archive.</p></div><div class="mech-grid">{patterns}</div></section>
<section class="screenings" id="screening"><div class="section-head"><div><p class="small">03 / The screening room</p><h2>Watch the games</h2></div></div><div class="screen-grid">{screens}</div></section>
<section class="archive" id="archive"><div class="section-head"><div><p class="small">04 / The collection</p><h2>{esc(title)}</h2></div><p>Open any case to see the story, the rival, the lesson and the evidence.</p></div>{timeline(cases)}<div class="filter-bar" id="filters"><div class="filter-row"><span class="small">Theme</span>{filters}</div>{filter2}<div class="filter-row"><span class="small">Selection</span><button class="filter" type="button" data-group="pick" data-value="All" aria-pressed="true">All</button><button class="filter" type="button" data-group="pick" data-value="1" aria-pressed="false">Curator picks</button><label class="search">Search <input id="search" type="search" placeholder="Search cases" autocomplete="off"></label></div></div><p class="result" id="result" aria-live="polite">{len(cases)} cases</p><div class="cases">{''.join(groups)}</div><p class="empty" id="empty" hidden>No matching cases. Try another theme or search.</p></section></div>
<section class="method" id="method"><div class="wrap"><p class="small">05 / Method and evidence</p><h2>What we know.</h2><div class="method-grid"><div><h3>Archive and interpretation</h3><p>Historical claims are distinct from the curator’s lessons. The themes describe the archive, not ratings.</p><h3>Image and video provenance</h3><p>Case thumbnails favour genuine games, period hardware and branded media. Credited archival photographs are retained; related gameplay and trailer previews are supplied by their video host, not copied into the archive or claimed as openly licensed stills. The linked video and any available fallback photograph are credited within each case. No AI-generated images are used.</p></div></div></div></section></main>
<div class="wrap"><section class="next"><div><p class="small">Continue the archive</p><h2>{esc(nexttitle)}</h2></div><div class="next-copy"><p><a class="button" href="{nextlink}">Open {'the index' if nexted is None and edition is not None else 'the next edition'} →</a></p></div></section><footer class="foot small"><span>Gaming Turning Points · Matthew Batcheldor</span><a href="#top">Back to top ↑</a></footer></div><script src="{prefix}assets/gaming.js?v=20261227b"></script></body></html>'''
 out=ROOT/('the-index/index.html' if edition is None else 'index.html' if edition==0 else f'edition-{edition+1:02d}/index.html')
 out.parent.mkdir(exist_ok=True,parents=True);out.write_text(content,encoding='utf-8')
for e in [*range(len(E)),None]:render(e)
