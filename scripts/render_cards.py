"""Render AL profile cards with staged SVG motion, using only local real data.
Run from any directory with Python 3.9+; STATIC=1 renders final frames.
"""
import calendar
import json
import os
from datetime import date, timedelta
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATIC = os.getenv('STATIC') == '1'
BLUE, INK, MUTED, BG, LINE = '#2858c7', '#24251f', '#65675e', '#f7f5ed', '#d8d4c8'
BASE = """text{font-family:Arial,sans-serif}.mono{font-family:monospace;letter-spacing:1px}.serif{font-family:Georgia,'Times New Roman',serif}.ascii{font-family:'DejaVu Sans Mono',monospace;font-weight:700;white-space:pre}.count-frame,.shine,.glint{display:none}"""
MOTION = """
@keyframes enter{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:translateY(0)}}
@keyframes ink{from{opacity:0}to{opacity:1}}
@keyframes bounce{0%{opacity:0;transform:translateY(45px) rotate(-6deg) scale(.84)}60%{opacity:1;transform:translateY(-4px) rotate(1.5deg) scale(1.02)}82%{transform:translateY(2px) rotate(-.5deg) scale(.99)}100%{opacity:1;transform:none}}
@keyframes pop{0%{opacity:0;transform:scale(.15)}68%{opacity:1;transform:scale(1.13)}100%{opacity:1;transform:scale(1)}}
@keyframes grow{from{transform:scaleY(0);opacity:.35}to{transform:scaleY(1);opacity:1}}
@keyframes slide{from{opacity:0;transform:translateX(-18px)}to{opacity:1;transform:translateX(0)}}
@keyframes breathe{0%,100%{opacity:1}50%{opacity:.3}}
@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(3px,-3px)}}
@keyframes sweep{0%{transform:translateX(-180px)}34%,100%{transform:translateX(430px)}}
@keyframes frame{0%,99%{opacity:1}100%{opacity:0}}
.enter,.slide,.tile,.cell,.bar,.arrow{transform-box:fill-box}
.enter{animation:enter .85s cubic-bezier(.18,.72,.26,1) var(--d,0s) both}
.slide{animation:slide .65s ease-out var(--d,0s) both}
.tile{transform-origin:center;animation:bounce 1.15s cubic-bezier(.2,.72,.3,1) var(--d,0s) both}
.ascii,.fade{animation:ink .35s ease-out var(--d,0s) both}
.cell{transform-origin:center;animation:pop .48s ease-out var(--d,0s) both}
.bar{transform-origin:bottom;animation:grow .92s cubic-bezier(.16,.8,.25,1) var(--d,0s) both}
.pulse{animation:breathe 1.7s ease-in-out infinite}
.arrow{animation:drift 1.85s ease-in-out infinite}
.shine,.glint{display:inline}
.glint{animation:sweep 6s ease-in-out var(--d,0s) infinite}
.count-frame{display:inline;opacity:0;animation:frame var(--t) linear var(--d) forwards}
.count-final{animation:ink .12s linear var(--d,0s) both}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transform:none!important}.count-frame,.shine,.glint{display:none!important}.count-final{opacity:1!important}}
"""

def txt(x,y,s,size=18,fill=INK,weight=400,cls='',delay=0,extra=''):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" class="{cls}" style="--d:{delay:.3f}s" {extra}>{escape(str(s))}</text>'

def rect(x,y,w,h,fill,rx=8,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'

def group(content, cls='enter', delay=0):
    return f'<g class="{cls}" style="--d:{delay:.3f}s">{content}</g>'

def card(name,w,h,body,bg=BG,title=None,outer=True):
    title=escape(title or name.replace('-',' ').title())
    background=rect(1,1,w-2,h-2,bg,10, f"stroke=\"{LINE}\"") if outer else ""
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title><style>{BASE}{"" if STATIC else MOTION}</style>{background}{body}</svg>'
    (ROOT/'cards').mkdir(exist_ok=True)
    (ROOT/'cards'/f'{name}.svg').write_text(svg,encoding='utf-8')

def portrait(x,y,width):
    lines=(ROOT/'data'/'portrait.txt').read_text(encoding='utf-8').splitlines()
    cw=width/max(map(len,lines)); fs=cw/.68; step=width/len(lines)
    return ''.join(f'<text x="{x}" y="{y+(i+1)*step:.2f}" font-size="{fs:.3f}" textLength="{width}" lengthAdjust="spacingAndGlyphs" fill="{INK}" class="ascii" xml:space="preserve" style="--d:{.28+i*.024:.3f}s">{escape(row)}</text>' for i,row in enumerate(lines))

def arrow(x,y,color=BLUE):
    return f'<g class="arrow"><path d="M{x} {y+12} l12 -12 m-9 0 h9 v9" fill="none" stroke="{color}" stroke-width="1.7"/></g>'

def countup(x,y,n,size,begin=2.2,duration=1.25):
    frames=24; tick=duration/frames
    result=txt(x,y,f'{n:,}',size,INK,400,'serif count-final',begin+duration)
    if not STATIC:
        for i in range(frames):
            v=round(n*i/frames)
            result+=f'<text x="{x}" y="{y}" fill="{INK}" font-size="{size}" class="serif count-frame" style="--d:{begin+i*tick:.4f}s;--t:{tick:.4f}s">{v:,}</text>'
    return result

# Hero: timed typography, periodic gradient shimmer, and real ASCII rows.
b=txt(30,35,'AL / ENGINEERING PORTFOLIO',11,MUTED,400,'mono fade',.05)
b+=f'<path d="M30 49 H810" stroke="{LINE}"/>'
b+=txt(30,116,'Abderrahmane',58,INK,400,'serif enter',.15)
b+=txt(30,177,'Loukrati',64,BLUE,400,'serif enter',.38)
if not STATIC:
    b+='''<defs><linearGradient id="name-light" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="110" y2="0" gradientTransform="translate(-180 0)"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#a5c5ff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/><animateTransform attributeName="gradientTransform" type="translate" values="-180 0;380 0;380 0" keyTimes="0;.35;1" begin="1.5s" dur="6s" repeatCount="indefinite"/></linearGradient></defs>'''
    b+=txt(30,177,'Loukrati',64,'url(#name-light)',400,'serif shine enter',.38)
b+=txt(32,217,'Data & AI Engineering Student',19,INK,600,'enter',.65)+txt(32,243,'ENSA Safi · Morocco',15,MUTED,400,'enter',.8)
b+=txt(32,278,'Data Engineering / Machine Learning / Agentic AI',13,MUTED,400,'enter',.95)
b+=group(f'<circle cx="38" cy="309" r="4" fill="{BLUE}" class="pulse"/>'+txt(50,313,'PFA 2027 · 2 months · Available from June',13,BLUE,600),'enter',1.15)
b+=portrait(535,55,260)+txt(665,344,'PORTRAIT / ASCII',9,MUTED,400,'mono fade',2.65,'text-anchor="middle"')
card('hero',840,365,b,title='Abderrahmane Loukrati — Data and AI Engineering Student')
card('portrait',340,365,portrait(18,8,304)+txt(170,344,'AL / ASCII PORTRAIT',11,MUTED,400,'mono fade',2.65,'text-anchor="middle"'))

# Focus tiles: staggered whole-tile entrance, layered text, repeating light pass.
for i,(name,title,lines,color,bg) in enumerate([
 ('data','Data Engineering',['Python / SQL','Modeling & pipelines','Building data foundations'],'#214fc2','#e5edfc'),
 ('ml','Machine Learning',['ML / NLP / Deep Learning','Stanford / DeepLearning.AI','Consolidating foundations'],'#a23a35','#f7e3df'),
 ('agents','Agentic AI',['LLMs / RAG','Multi-agent systems','Exploration & learning'],'#805b0e','#f6edca')]):
    delay=3.35+i*.23
    tile=rect(3,3,264,164,bg,10,f'stroke="{LINE}"')
    tile+=txt(17,27,f'{i+1:02d} / FIELD',11,color,600,'mono slide',delay+.25)
    tile+=txt(17,70,title,24,INK,400,'serif enter',delay+.42)
    for j,line in enumerate(lines): tile+=txt(17,100+j*21,line,13,INK,400,'slide',delay+.56+j*.11)
    tile+=arrow(234,18,color)
    if not STATIC:
        tile+='''<defs><clipPath id="tile-clip"><rect x="3" y="3" width="264" height="164" rx="10"/></clipPath><linearGradient id="tile-light"><stop offset="0" stop-color="white" stop-opacity="0"/><stop offset=".5" stop-color="white" stop-opacity=".6"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient></defs>'''
        tile+=f'<g clip-path="url(#tile-clip)"><g class="glint" style="--d:{delay+1.2:.3f}s"><path d="M-110 0 H-50 L25 170 H-35 Z" fill="url(#tile-light)"/></g></g>'
    card(name,270,170,group(tile,'tile',delay),bg,title=title,outer=False)

# Real contribution data only. All dates included in the monthly totals.
p=ROOT/'data'/'contributions.json'
d=json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
days=d.get('days',[])
if days:
    vals={date.fromisoformat(x['date']):int(x['contributionCount']) for x in days}
    end=max(vals); start=min(vals); total=sum(vals.values()); active=sum(v>0 for v in vals.values()); best=max(vals.values()); longest=run=0
    span=[start+timedelta(days=i) for i in range((end-start).days+1)]
    for dt in span:
        run=run+1 if vals.get(dt,0)>0 else 0
        longest=max(longest,run)
    current=0; cursor=end if vals.get(end,0)>0 else end-timedelta(days=1)
    while cursor>=start and vals.get(cursor,0)>0:
        current+=1; cursor-=timedelta(days=1)
    anchor=start-timedelta(days=(start.weekday()+1)%7)
    cols=((end-anchor).days//7)+1; step=min(14.5,780/cols)
    colors=['#e3e1d8','#c7d7fa','#90b0ef','#527ddd','#2858c7']
    b=txt(28,48,'Every day, in blue',34,INK,400,'serif enter',.72)+txt(812,46,'GITHUB CONTRIBUTION CALENDAR',10,MUTED,400,'mono fade',.9,'text-anchor="end"')
    lastmonth=None
    for dt in span:
        v=vals.get(dt,0); delta=(dt-anchor).days; col,row=divmod(delta,7)
        level=0 if not v else min(4,1+int(3*v/max(1,best)))
        b+=rect(30+col*step,75+row*step,step-2.5,step-2.5,colors[level],2,f'class="cell" style="--d:{1.0+col*.025+row*.025:.3f}s"')
        if (dt.year,dt.month)!=lastmonth:
            lastmonth=(dt.year,dt.month)
            if col<cols-2: b+=txt(30+col*step,194,calendar.month_abbr[dt.month],10,MUTED,400,'fade',2.55)
    b+=txt(28,218,f'{start.isoformat()} — {end.isoformat()}',11,MUTED,400,'fade',2.6)
    b+=txt(683,218,'Less',10,MUTED,400,'fade',2.6)
    for i,c in enumerate(colors): b+=rect(714+i*13,208,10,10,c,2,'class="cell" style="--d:2.6s"')
    b+=txt(782,218,'More',10,MUTED,400,'fade',2.6)
    card('activity',840,236,b,title=f'GitHub calendar: {total:,} contributions, {active} active days')
    months={}
    for dt in span: months[(dt.year,dt.month)]=months.get((dt.year,dt.month),0)+vals.get(dt,0)
    items=list(months.items()); peak=max(1,max(months.values()))
    b=txt(28,34,'CONTRIBUTIONS IN THE LAST 365 DAYS',12,MUTED,400,'mono fade',2.0)
    b+=countup(28,90,total,48,2.12,1.16)
    b+=txt(28+len(f'{total:,}')*27+12,90,'contributions',32,INK,400,'serif enter',2.12)
    bw=565/len(items); base=268
    for i,((year,month),v) in enumerate(items):
        h=130*v/peak; x=28+i*bw; delay=2.35+i*.085
        b+=rect(round(x,2),round(base-max(2,h),2),round(bw-8,2),round(max(2,h),2),BLUE if v==peak else INK,4,f'class="bar" style="--d:{delay:.3f}s"')
        label=calendar.month_abbr[month]
        if i in (0,len(items)-1) and len(items)>12: label+=f" '{str(year)[-2:]}"
        b+=txt(round(x+(bw-8)/2,2),base+19,label,9,MUTED,400,'fade',delay,'text-anchor="middle"')
        if v==peak: b+=txt(round(x+(bw-8)/2,2),round(base-h-8,2),v,12,BLUE,600,'fade',delay+.85,'text-anchor="middle"')
    for i,(value,label) in enumerate([(f'{current} / {longest}','Current / longest streak (days)'),(f'{active} / {len(span)}','Active days'),(str(best),'Busiest day')]):
        y=91+i*76; delay=2.7+i*.2
        b+=txt(625,y,value,31,INK,400,'serif enter',delay)+txt(625,y+20,label,11,MUTED,400,'fade',delay+.2)
        if i<2: b+=f'<path d="M625 {y+35} H809" stroke="{LINE}"/>'
    card('monthly',840,310,b,title=f'{total:,} contributions; {current} current streak; {longest} longest streak; {active} active days; {best} busiest day')
else:
    for name,title in [('activity','CONTRIBUTION ACTIVITY'),('monthly','MONTHLY CONTRIBUTIONS')]:
        card(name,840,120,txt(28,35,title,13,BLUE,650,'mono')+txt(28,70,'Awaiting first GitHub data refresh',22,INK,650)+txt(28,96,'Run the workflow to render real contribution data.',14,MUTED))

for i,(name,title,tag,lines) in enumerate([
 ('kroschu','KROSCHU — IT Stock Management','INTERNSHIP PROJECT',['Inventory management, REST APIs and NLP assistant.','PostgreSQL / Express / FastAPI / Docker']),
 ('ardcenter','ArdCenter — AgriTech','TEAM PROJECT',['Agricultural marketplace and AI-assisted services.','Full-stack development / Artificial Intelligence'])]):
    delay=4.6+i*.2
    b=txt(28,30,tag,12,BLUE,650,'mono fade',delay)+txt(28,62,title,24,INK,400,'serif enter',delay+.1)+txt(28,91,lines[0],15,MUTED,400,'enter',delay+.22)+txt(28,116,lines[1],13,BLUE,400,'enter',delay+.33)+group(arrow(782,49),'fade',delay+.35)
    card(name,840,140,b,title=title)
