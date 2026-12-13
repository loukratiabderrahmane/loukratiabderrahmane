"""Generate original self-contained SVG cards. No external dependencies."""
import json, os, calendar
from pathlib import Path
from datetime import date, timedelta
from html import escape
ROOT=Path(__file__).resolve().parents[1]
STATIC=os.getenv('STATIC')=='1'
BLUE='#2858c7'; INK='#24251f'; MUTED='#65675e'; BG='#f7f5ed'; LINE='#d8d4c8'; CYAN=BLUE
SERIF="Georgia, 'Times New Roman', serif"
def text(x,y,s,size=18,fill=INK,weight=400,cls=''):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" class="{cls}">{escape(str(s))}</text>'
def rect(x,y,w,h,fill,rx=8,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'
def card(name,w,h,body,bg=BG):
    style="text{font-family:Arial,sans-serif}.mono{font-family:monospace;letter-spacing:1px}.serif{font-family:Georgia,'Times New Roman',serif}.ascii{font-family:'DejaVu Sans Mono',monospace;font-weight:700;white-space:pre}"
    if not STATIC: style+=' .reveal{animation:rise .65s ease-out both}.pulse{animation:glow 2s ease-in-out infinite alternate}.ascii{animation:ink .28s ease-out both;animation-delay:var(--delay)}.bar{transform-box:fill-box;transform-origin:bottom;animation:grow .9s ease-out both}.cell{animation:ink .5s ease-out both;animation-delay:var(--delay)}@keyframes rise{from{opacity:0;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}@keyframes ink{from{opacity:0}to{opacity:1}}@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}@keyframes glow{from{opacity:.45}to{opacity:1}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(name.replace("-"," ").title())}</title><style>{style}</style>{rect(1,1,w-2,h-2,bg,8, f"stroke=\"{LINE}\"")}<g class="reveal">{body}</g></svg>'
    (ROOT/'cards'/f'{name}.svg').write_text(svg,encoding='utf-8')
def portrait(x,y,width):
    lines=(ROOT/'data'/'portrait.txt').read_text().splitlines(); cw=width/160; fs=cw/.68; step=width/96
    return ''.join(f'<text x="{x}" y="{y+(i+1)*step:.2f}" font-size="{fs:.3f}" textLength="{width}" lengthAdjust="spacingAndGlyphs" fill="{INK}" class="ascii" xml:space="preserve" style="--delay:{i*.018:.3f}s">{escape(row)}</text>' for i,row in enumerate(lines))
# Editorial paper hero, portrait drawn as actual characters, not a bitmap.
b=text(30,35,'AL / ENGINEERING PORTFOLIO',11,MUTED,400,'mono')
b+=f'<path d="M30 49 H810" stroke="{LINE}"/>'
b+=text(30,116,'Abderrahmane',58,INK,400,'serif')+text(30,177,'Loukrati',64,BLUE,400,'serif')
b+=text(32,217,'Data & AI Engineering Student',19,INK,600)+text(32,243,'ENSA Safi · Morocco',15,MUTED)
b+=text(32,278,'Data Engineering / Machine Learning / Agentic AI',13,MUTED)
b+=f'<circle cx="38" cy="309" r="4" fill="{BLUE}" class="pulse"/>'+text(50,313,'PFA 2027 · 2 months · Available from June',13,BLUE,600)
b+=portrait(535,55,260)+text(665,344,'PORTRAIT / ASCII',9,MUTED,400,'mono').replace('x="665"','x="665" text-anchor="middle"')
card('hero',840,365,b)
card('portrait',340,365,portrait(18,8,304)+text(170,344,'AL / ASCII PORTRAIT',11,MUTED,400,'mono').replace('x="170"','x="170" text-anchor="middle"'))
for name,no,title,lines,color,bg in [('data','01','Data Engineering',['Python / SQL','Modeling & pipelines','Building data foundations'],'#214fc2','#e5edfc'),('ml','02','Machine Learning',['ML / NLP / Deep Learning','Stanford / DeepLearning.AI','Consolidating foundations'],'#a23a35','#f7e3df'),('agents','03','Agentic AI',['LLMs / RAG','Multi-agent systems','Exploration & learning'],'#805b0e','#f6edca')]:
    b=text(17,27,no+' / FIELD',11,color,600,'mono')+text(17,70,title,24,INK,400,'serif')
    for i,line in enumerate(lines): b+=text(17,100+i*21,line,13,INK)
    b+=f'<path d="M234 30 L246 18 M237 18 H246 V27" fill="none" stroke="{color}" stroke-width="1.5"/>'
    card(name,270,170,b,bg)
# Real contribution data only; initial empty state is explicitly labelled.
p=ROOT/'data'/'contributions.json'; d=json.loads(p.read_text()) if p.exists() else {}; days=d.get('days',[])
if days:
    vals={date.fromisoformat(x['date']):int(x['contributionCount']) for x in days}; end=max(vals); start=min(vals); total=sum(vals.values()); active=sum(v>0 for v in vals.values()); best=max(vals.values()); streak=run=0
    for dt in sorted(vals):
        run=run+1 if vals[dt]>0 else 0; streak=max(streak,run)
    b=text(28,36,'CONTRIBUTION ACTIVITY',13,CYAN,650,'mono')+text(28,77,f'{total:,} contributions',32,INK,400,'serif')+text(28,105,f'{active} active days   /   longest streak {streak} days   /   peak {best}',15,MUTED)
    anchor=start-timedelta(days=(start.weekday()+1)%7); cols=((end-anchor).days//7)+1; step=min(14,780/cols); colors=['#e3e1d8','#c7d7fa','#90b0ef','#527ddd','#2858c7']; mx=max(1,best)
    for dt,v in sorted(vals.items()):
        delta=(dt-anchor).days; level=0 if not v else min(4,1+int(3*v/mx)); b+=rect(30+(delta//7)*step,128+(delta%7)*14,step-3,11,colors[level],2, f'class="cell" style="--delay:{(delta//7)*.018:.3f}s"')
    b+=text(28,248,f'{start.isoformat()} — {end.isoformat()} · GitHub contribution calendar',12,MUTED)
    card('activity',840,270,b)
    months={}
    for dt,v in sorted(vals.items()): months[(dt.year,dt.month)]=months.get((dt.year,dt.month),0)+v
    items=list(months.items())[-12:]; peak=max(1,max(v for k,v in items)); b=text(28,34,'MONTHLY CONTRIBUTIONS',13,CYAN,650,'mono'); bw=770/len(items)
    for i,((y,m),v) in enumerate(items):
        h=105*v/peak; x=35+i*bw; b+=rect(x,157-h,bw-13,max(2,h),BLUE if v==peak else "#c6d6f8",4,'class="bar"')+text(x,149-h,str(v),11,MUTED)+text(x,180,calendar.month_abbr[m],11,MUTED)
    card('monthly',840,202,b)
else:
    for name,title in [('activity','CONTRIBUTION ACTIVITY'),('monthly','MONTHLY CONTRIBUTIONS')]:
        card(name,840,120,text(28,35,title,13,CYAN,650,'mono')+text(28,70,'Awaiting first GitHub data refresh',22,INK,650)+text(28,96,'Run the workflow to render real contribution data.',14,MUTED))
for name,title,tag,lines in [('kroschu','KROSCHU — IT Stock Management','INTERNSHIP PROJECT',['Inventory management, REST APIs and NLP assistant.','PostgreSQL / Express / FastAPI / Docker']),('ardcenter','ArdCenter — AgriTech','TEAM PROJECT',['Agricultural marketplace and AI-assisted services.','Full-stack development / Artificial Intelligence'])]:
    b=text(28,30,tag,12,CYAN,650,'mono')+text(28,62,title,24,INK,400,'serif')+text(28,91,lines[0],15,MUTED)+text(28,116,lines[1],13,CYAN)+f'<path d="M782 65 L798 49 M786 49 H798 V61" fill="none" stroke="{BLUE}" stroke-width="1.8"/>'
    card(name,840,140,b)
