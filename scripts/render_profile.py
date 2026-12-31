#!/usr/bin/env python3
"""
Draws the profile README's pictures into profile/, in the style of the portfolio site.

Each picture comes in four versions: light and dark, computer and phone. README.md picks
one with <picture>. Text is stored as outlines, so it looks the same on every device.
The contributions card uses data/contributions.json (see fetch_contributions.py); the
examples inside the project cards are illustrations, not real output.

Run: pip install -r scripts/requirements.txt && python scripts/render_profile.py
"""
import json, math, os, random
from html import escape
import uharfbuzz as hb
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
OUT=os.path.join(ROOT,"profile")
_f={}
def font(name,**ax):
    k=(name,tuple(sorted(ax.items())))
    if k not in _f:
        face=hb.Face(hb.Blob.from_file_path(f"{ROOT}/fonts/ttf/{name}.ttf")); f=hb.Font(face)
        if ax: f.set_variations(ax)
        _f[k]=(f,face.upem,{},len(_f))
    return _f[k]
class Doc:
    """One SVG. Text becomes outlines, each glyph stored once."""
    def __init__(s,w,h,label): s.w,s.h,s.label,s.b,s.defs,s.css,s.g=w,h,label,[],[],"",{}
    def add(s,*x): s.b.extend(x)
    def shape(s,txt,f,**k):
        b=hb.Buffer(); b.add_str(txt); b.guess_segment_properties(); hb.shape(f[0],b,{"kern":True,"liga":True}); return b
    def width(s,txt,size,f,ls=0):
        b=s.shape(txt,f); return sum(p.x_advance for p in b.glyph_positions)*size/f[1]+ls*max(0,len(txt)-1)
    def text(s,x,y,txt,size,f,fill,anchor="start",ls=0,attrs=""):
        fo,upem,cache,fid=f; b=s.shape(txt,f); sc=size/upem; w=s.width(txt,size,f,ls)
        x-= {"start":0,"middle":w/2,"end":w}[anchor]; cx=0; u=[]
        for gi,p in zip(b.glyph_infos,b.glyph_positions):
            g=gi.codepoint
            if g not in cache: cache[g]=pathof(fo,g)
            if cache[g]:
                id=f"g{fid}_{g}"; s.g[id]=cache[g]
                u.append(f'<use href="#{id}" x="{round(cx+p.x_offset)}" y="{-p.y_offset}"/>')
            cx+=p.x_advance+ls/sc
        s.b.append(f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({sc:.5f} {-sc:.5f})" {attrs}>{"".join(u)}</g>')
        return w
    def wrap(s,txt,size,f,maxw):
        L=[];l=""
        for w in txt.split():
            t=(l+" "+w).strip()
            if l and s.width(t,size,f)>maxw: L.append(l); l=w
            else: l=t
        return L+[l]
    def para(s,x,y,txt,size,f,fill,maxw,lh,**k):
        L=s.wrap(txt,size,f,maxw)
        for i,l in enumerate(L): s.text(x,y+i*lh,l,size,f,fill,**k)
        return y+(len(L)-1)*lh
    def save(s,name,h=None):
        h=h or s.h
        d="".join(f'<path id="{i}" d="{p}"/>' for i,p in s.g.items())+"".join(s.defs)
        c=f"<style>{s.css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if s.css else ""
        o=f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{h:.0f}" viewBox="0 0 {s.w} {h:.0f}" role="img" aria-label="{escape(s.label)}"><title>{escape(s.label)}</title>{c}<defs>{d}</defs>{"".join(s.b)}</svg>'
        os.makedirs(os.path.dirname(f"{OUT}/{name}"),exist_ok=True); open(f"{OUT}/{name}","w",encoding="utf-8").write(o)
        print(f"{name} {s.w}x{h:.0f} {len(o)//1024}KB")
def pathof(fo,g):
    r=[]; F=lambda *a:" ".join(str(round(v)) for v in a)
    d=hb.DrawFuncs()
    d.set_move_to_func(lambda x,y,c:r.append("M"+F(x,y))); d.set_line_to_func(lambda x,y,c:r.append("L"+F(x,y)))
    d.set_quadratic_to_func(lambda a,b,x,y,c:r.append("Q"+F(a,b,x,y))); d.set_cubic_to_func(lambda a,b,e,f,x,y,c:r.append("C"+F(a,b,e,f,x,y)))
    d.set_close_path_func(lambda c:r.append("Z")); fo.draw_glyph(g,d); return "".join(r)
def load():
    d=json.load(open(os.path.join(ROOT,"data","contributions.json"),encoding="utf-8"))
    return d

# ---- the portfolio's typefaces and colours
S=lambda w:font("Geist",wght=w)
M=lambda w=450:font("GeistMono",wght=w)
MONTHS="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
IT=font("SerifItalic"); AR=font("PlexArabic")
T={"dark":dict(bg="#0a0a0b",panel="#121215",p2="#1a1a1f",line="#232327",l2="#3a3a40",tx="#f3f2ee",lead="#d3d2ce",mu="#a0a0a9",ac="#c8f542",ai="#0b1000",at="#c8f542",so="#222a12",data="#6ea8ff",wa="#ff7a59",ws="#33190f",tag="#1e1e22",glow=.17),
   "light":dict(bg="#f4f2ec",panel="#fbfaf6",p2="#ffffff",line="#dfddd5",l2="#c2c0b8",tx="#0e0e10",lead="#2f2f33",mu="#5a5a63",ac="#c8f542",ai="#0b1000",at="#41680a",so="#e6f1c4",data="#2a5fd4",wa="#c43a15",ws="#fae2d9",tag="#eceae3",glow=.22)}
BASE="@keyframes ping{0%{transform:scale(.5);opacity:.9}100%{transform:scale(1.7);opacity:0}}.ping{transform-box:fill-box;transform-origin:center;animation:ping 2.2s cubic-bezier(0,0,.2,1) infinite}@keyframes up{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}.up{animation:up .6s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleX(0)}to{transform:scaleX(1)}}.gr{transform-box:fill-box;transform-origin:left;animation:gr .8s cubic-bezier(.2,.8,.2,1) both}"
def rect(d,x,y,w,h,f,r=0,st="",a="",sw=1): d.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{f}"'+(f' stroke="{st}" stroke-width="{sw}"' if st else "")+f' {a}/>')
def grp(d,cls,delay,fn): d.add(f'<g class="{cls}" style="animation-delay:{delay:.2f}s">');r=fn();d.add("</g>");return r
def pill(d,x,y,s,f,c,size=15,h=30,anchor="start",st="",ft=None):
    ft=ft or S(550);w=d.width(s,size,ft)+26
    if anchor=="end":x-=w
    rect(d,x,y,w,h,f,h/2,st);d.text(x+13,y+h/2+size*.35,s,size,ft,c);return w
def tags(d,x,y,items,t,maxw,size=14):
    X=x
    for s in items:
        w=d.width(s,size,M(500))+20
        if X+w>x+maxw+1: X=x;y+=34
        rect(d,X,y,w,27,t["tag"],8,t["line"]);d.text(X+10,y+18.5,s,size,M(500),t["lead"]);X+=w+7
    return y+27
def field(d,W,H,t,r=20):
    d.defs.append(f'<clipPath id="card"><rect width="{W}" height="{H:.0f}" rx="{r}"/></clipPath>')
def hero(th,ph):
    t=T[th];W=360 if ph else 880;H=640 if ph else 486;m=20 if ph else 36
    d=Doc(W,H,"Zakariae Chelle. AI and data science at EMSI Tangier, Morocco. I build intelligent platforms: fine-tuned local LLMs, RAG and multi-agent systems, plus the data pipelines, APIs and dashboards that make them usable.")
    d.css=BASE+"@keyframes tw{0%,100%{opacity:.35}50%{opacity:1}}.tw{animation:tw 6s ease-in-out infinite}"
    field(d,W,H,t);d.defs.append(f'<radialGradient id="gl"><stop offset="0" stop-color="{t["ac"] if th=="dark" else "#8fb02a"}" stop-opacity="{t["glow"]}"/><stop offset="1" stop-color="{t["ac"]}" stop-opacity="0"/></radialGradient>')
    d.add('<g clip-path="url(#card)">');rect(d,0,0,W,H,t["bg"])
    g=48 if not ph else 40
    d.add(f'<path d="{"".join(f"M{x} 0V{H}" for x in range(g//2,W,g))}{"".join(f"M0 {y}H{W}" for y in range(g//2,H,g))}" stroke="{t["line"]}" stroke-opacity=".75" fill="none"/>')
    d.add(f'<circle cx="{W*.88:.0f}" cy="{40}" r="{380 if not ph else 230}" fill="url(#gl)"/>')
    # constellation, like the portfolio's background
    rnd=random.Random(11);pts=[]
    while len(pts)<(34 if not ph else 20):
        p=(rnd.uniform(10,W-10),rnd.uniform(10,H-(130 if not ph else 240)))
        if (p[0]<(690 if not ph else 350) and (195 if not ph else 225)<p[1]<(330 if not ph else 420)) or (p[1]<66 and p[0]<330): continue
        if all(math.dist(p,q)>46 for q in pts):pts.append(p)
    R=96 if not ph else 78;e=[(a,b) for i,a in enumerate(pts) for b in pts[i+1:] if math.dist(a,b)<R]
    for k in range(3):
        d.add(f'<g class="tw" style="animation-delay:-{k*2}s"><path d="{"".join(f"M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}" for a,b in e[k::3])}" stroke="{t["at"]}" stroke-opacity=".3" fill="none"/>'+"".join(f'<circle cx="{p[0]:.0f}" cy="{p[1]:.0f}" r="{1.6+(i%3)*.5}" fill="{t["at"]}" fill-opacity=".75"/>' for i,p in enumerate(pts[k::3]))+"</g>")
    lab="AI and data science, EMSI Tangier" if not ph else "AI and data science, EMSI"
    fs=15;w=d.width(lab,fs,S(500))+46;rect(d,m,m-4,w,36,t["bg"],18,t["l2"])
    d.add(f'<circle class="ping" cx="{m+18}" cy="{m+14}" r="9" fill="none" stroke="{t["at"]}"/><circle cx="{m+18}" cy="{m+14}" r="4.5" fill="{t["ac"]}" stroke="{t["at"]}" stroke-width="{0 if th=="dark" else 1}"/>');d.text(m+33,m+19,lab,fs,S(500),t["tx"])
    if not ph: d.text(W-m,m+19,"Tangier, Morocco",15,M(),t["mu"],anchor="end")
    if ph:
        d.text(m-3,m+122,"Zakariae",82,S(640),t["tx"],ls=-4.2);d.text(m,m+196,"Chelle",88,IT,t["at"],ls=-2);y=m+242
    else:
        k=(W-2*m+2)/(d.width("Zakariae",138,S(640),-7.6)+18+d.width("Chelle",148,IT,-4.5));w=d.text(m-5,m+152,"Zakariae",138*k,S(640),t["tx"],ls=-7.6*k);d.text(m-5+w+18*k,m+152,"Chelle",148*k,IT,t["at"],ls=-4.5*k);y=m+206
    y=d.para(m,y,"I build intelligent platforms: fine-tuned local LLMs, RAG and multi-agent systems, plus the data pipelines, APIs and dashboards that make them usable.",20.5 if not ph else 18,S(420),t["lead"],640 if not ph else W-2*m,31 if not ph else 27)
    st=[("Ingest","PostgreSQL, Kafka"),("Model","QLoRA, PyTorch"),("Reason","RAG, LangGraph"),("Serve","FastAPI, Docker"),("Monitor","Prometheus")]
    if not ph:
        y=H-98;d.add(f'<path d="M{m} {y-24}H{W-m}" stroke="{t["line"]}"/>');s=(W-2*m)/5
        d.css+=f"@keyframes sw{{from{{transform:translateX(-90px)}}to{{transform:translateX({W-2*m}px)}}}}.sw{{animation:sw 5s linear infinite}}"
        d.defs.append(f'<linearGradient id="pu"><stop offset="0" stop-color="{t["ac"]}" stop-opacity="0"/><stop offset="1" stop-color="{t["ac"]}"/></linearGradient><clipPath id="pc"><rect x="{m}" y="{y-4}" width="{W-2*m}" height="20"/></clipPath>')
        d.add(f'<path d="M{m} {y+6}H{W-m}" stroke="{t["l2"]}"/><g clip-path="url(#pc)"><rect class="sw" x="{m}" y="{y+4.5}" width="90" height="3" rx="1.5" fill="url(#pu)"/></g>')
        for i,(a,b) in enumerate(st):
            x=m+i*s;d.add(f'<circle cx="{x+5.5}" cy="{y+6}" r="5" fill="{t["bg"]}" stroke="{t["at"]}" stroke-width="1.5"/>');d.text(x,y+38,a,18,S(600),t["tx"]);d.text(x,y+60,b,14 if len(b)<16 else 13.6,M(),t["mu"],ls=-.3)
    else:
        y+=36;y1=y+4*37;d.css+=f"@keyframes sw{{from{{transform:translateY(-60px)}}to{{transform:translateY({y1-y+10}px)}}}}.sw{{animation:sw 4s linear infinite}}"
        d.defs.append(f'<linearGradient id="pu" x2="0" y2="1"><stop offset="0" stop-color="{t["ac"]}" stop-opacity="0"/><stop offset="1" stop-color="{t["ac"]}"/></linearGradient><clipPath id="pc"><rect x="{m}" y="{y}" width="20" height="{y1-y}"/></clipPath>')
        d.add(f'<path d="M{m+5.5} {y}V{y1}" stroke="{t["l2"]}"/><g clip-path="url(#pc)"><rect class="sw" x="{m+4}" y="{y}" width="3" height="60" rx="1.5" fill="url(#pu)"/></g>')
        for i,(a,b) in enumerate(st):
            yy=y+i*37;d.add(f'<circle cx="{m+5.5}" cy="{yy}" r="5" fill="{t["bg"]}" stroke="{t["at"]}" stroke-width="1.5"/>');d.text(m+24,yy+6,a,17,S(600),t["tx"]);d.text(m+106,yy+6,b,15,M(),t["mu"],ls=-.3)
        H=y1+32
    d.add("</g>");d.add(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="20" fill="none" stroke="{t["line"]}"/>')
    d.b=[b.replace(f'height="{640}"',f'height="{H}"') for b in d.b]; d.defs=[x.replace('height="640"',f'height="{H}"') for x in d.defs]
    d.save(f'hero-{th}{"-phone" if ph else ""}.svg',H+14)
def button(name,s,th,solid):
    t=T[th];d=Doc(0,0,s);f=S(560);w=d.width(s,17,f)+(68 if solid else 48);d.w=round(w+2)
    rect(d,1,1,w,46,t["ac"] if solid else "none",23,t["l2"] if not solid else "",sw=1.2);d.text(25,30.5,s,17,f,t["ai"] if solid else t["tx"])
    if solid:d.add(f'<path d="M{w-36:.0f} 30L{w-25:.0f} 19M{w-33:.0f} 18.5H{w-24.5:.0f}V27" fill="none" stroke="{t["ai"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    d.save(f'{name}-{th}.svg',48)
def title(name,a,b,sub,th,ph):
    t=dict(T[th]);W=360 if ph else 880;d=Doc(W,0,f"{a} {b}");tx="#f0f6fc" if th=="dark" else "#1f2328";sz=40 if ph else 52
    w=d.text(0,54 if ph else 66,a,sz,S(620),tx,ls=-1.6);d.text(w+11,54 if ph else 66,b,sz*1.08,IT,t["at"],ls=-.8)
    if sub and not ph:d.text(W,64,sub,16,M(),"#9198a1" if th=="dark" else "#59636e",anchor="end")
    d.save(f'{name}-{th}{"-phone" if ph else ""}.svg',78 if ph else 92)
# ---- demos. Each draws in a W x H frame
def node(d,x,y,w,s,t,c,h=42,sz=16.5):
    rect(d,x,y,w,h,t["p2"],10,c,sw=1.3);d.add(f'<circle cx="{x+15:.0f}" cy="{y+h/2}" r="4" fill="{c}"/>');d.text(x+27,y+h/2+sz*.35,s,sz,S(560),t["tx"])
def sentiment(d,t,W,H,ph):
    ex=[("Livraison en retard, produit cassé.","Negative",0,"FR"),("المنتوج زوين بزاف","Positive",1,"Darija"),("Fits well and feels solid.","Positive",1,"EN")];n=3;h=(H-(n-1)*10)/n
    for i,(s,l,ok,lg) in enumerate(ex):
        y=i*(h+10);f=AR if lg=="Darija" else S(450);sz=20 if lg=="Darija" else 17
        def row():
            rect(d,0,y,W,h,t["p2"],12,t["line"])
            if ph:d.text(14,y+27,s,sz if lg=="Darija" else 16.5,f,t["tx"]);d.text(14,y+h-15,lg,14.5,M(),t["mu"])
            else:d.text(18,y+h/2+6,s,sz,f,t["tx"])
        grp(d,"up",.15+i*.4,row)
        def lab():
            w=d.width(l,15,S(580))+26;yy=y+h/2-15 if not ph else y+h-38
            rect(d,W-w-12,yy,w,30,t["so"] if ok else t["ws"],15);d.text(W-w+1,yy+20.3,l,15,S(580),t["at"] if ok else t["wa"])
            if not ph:d.text(W-w-24,yy+20,lg,14.5,M(),t["mu"],anchor="end")
        grp(d,"up",.55+i*.4,lab)
def fraud(d,t,W,H,ph):
    gate=W*.46;L=H-46;rows=[.14,.38,.62,.88];ys=[L*r for r in rows];bad=ys[1];Y=H-18
    d.css+=f"@keyframes m{{from{{transform:translateX(-60px)}}to{{transform:none}}}}.m{{animation:m 2.6s linear infinite}}@keyframes x{{0%{{transform:translate({-gate:.0f}px,0)}}56%{{transform:translate(-10px,0)}}62%{{transform:translate(8px,0)}}84%,100%{{transform:translate(8px,{Y-bad:.0f}px)}}}}.x{{animation:x 5.2s cubic-bezier(.4,.1,.5,1) infinite}}@keyframes al{{0%,80%{{opacity:.35}}86%,100%{{opacity:1}}}}.al{{animation:al 5.2s linear infinite}}"
    d.defs.append(f'<clipPath id="k1"><rect x="0" y="-9" width="{gate-3:.0f}" height="{H+20:.0f}"/></clipPath><clipPath id="k2"><rect x="{gate+3:.0f}" y="-9" width="{W-gate-3:.0f}" height="{H+20:.0f}"/></clipPath>')
    for y in ys:d.add(f'<path d="M0 {y:.0f}H{W:.0f}" stroke="{t["line"]}"/>')
    for c,f,r in(("k1",t["data"],6),("k2",t["at"],6)):
        s="".join(f'<circle cx="{q*60+[0,0,22,44][n]}" cy="{ys[n]:.0f}" r="{r}"/>' for n in(0,2,3) for q in range(int(W//60)+2));d.add(f'<g clip-path="url(#{c})"><g class="m" fill="{f}">{s}</g></g>')
    rect(d,gate-3,-4,6,L+4,t["tx"],3)
    lab="Fraud alert" if ph else "Alert, payment flagged";w=d.width(lab,16,S(580))+54;X=gate+8
    d.add('<g class="al">');rect(d,X-18,Y-17,w,34,t["ws"],17,t["wa"],sw=1.4);d.text(X+18,Y+5.6,lab,16,S(580),t["wa"]);d.add("</g>")
    d.add(f'<g transform="translate({gate:.0f} {bad:.0f})"><circle class="x" r="8" transform="translate(8 {Y-bad:.0f})" fill="{t["wa"]}"/></g>')
    d.text(0,Y+5.6,"Payments in",15,M(),t["mu"])
def studio(d,t,W,H,ph):
    d.css+="@keyframes d{to{stroke-dashoffset:-20}}.d{stroke-dasharray:4 6;animation:d 1s linear infinite}@keyframes ap{0%,100%{transform:none}50%{transform:scale(1.04)}}.ap{transform-box:fill-box;transform-origin:center;animation:ap 2.4s ease-in-out infinite}"
    q="Predict which customers leave";sz=17 if not ph else 16
    def ask():
        w=d.width(q,sz,S(450))+36;rect(d,0,0,w,40,t["p2"],20,t["l2"]);d.text(18,26,q,sz,S(450),t["tx"])
    grp(d,"up",.1,ask)
    N=[("CSV",t["data"],78),("Clean",t["mu"],90),("Train",t["at"],88)];y=60;tw=sum(n[2] for n in N);aw=128
    gap=(W-tw-aw)/3 if not ph else (W-tw)/2;x=0
    for i,(s,c,w) in enumerate(N):
        if i<2 or not ph:d.add(f'<path class="d" d="M{x+w:.0f} {y+21}H{x+w+gap:.0f}" stroke="{t["mu"]}" stroke-width="1.8"/>')
        grp(d,"up",.35+i*.2,lambda:node(d,x,y,w,s,t,c));x+=w+gap
    ax,ay=(W-aw,y) if not ph else (0,y+134)
    def ap():
        d.add('<g class="ap">');rect(d,ax,ay,aw if not ph else W,42,t["ac"],21);d.text(ax+(aw if not ph else W)/2,ay+27,"You approve",16.5,S(600),t["ai"],anchor="middle");d.add("</g>")
    grp(d,"up",1,ap)
    y=122
    for i,(s,v) in enumerate((("Model A",.6),("Model B",.86))):
        yy=y+i*34;d.text(0,yy+16,s,15,M(),t["mu"]);bw=W-80;rect(d,80,yy,bw,22,t["p2"],6,t["line"]);rect(d,80,yy,bw*v,22,t["ac"] if i else t["l2"],6,"",f'class="gr" style="animation-delay:{1.3+i*.2}s"')
        if i:d.text(80+bw*v-10,yy+16,"Best",14.5,S(620),t["ai"],anchor="end")
def reqmind(d,t,W,H,ph):
    sz=26 if not ph else 24;y=32 if not ph else 30;pos=[]
    for n,(a,b,c) in enumerate((("The system ","should",""),("respond ","quickly","."))):
        x=d.text(0,y,a,sz,S(450),t["tx"],ls=-.4)-(-6);w=d.width(b,sz,S(580))
        rect(d,x-5,y-sz*.93,w+10,sz*1.3,t["ac"],6,"",f'class="gr" style="animation-delay:{.5+n*.6}s"');d.text(x,y,b,sz,S(580),t["ai"])
        if c:d.text(x+w+6,y,c,sz,S(450),t["tx"])
        pos.append((x+w,y));y+=sz*1.62
    for n,s in enumerate(("Optional or required?","How many seconds?")):
        if ph: grp(d,"up",.9+n*.6,lambda:pill(d,0,92+n*42,s,t["p2"],t["at"],16,34,st=t["at"]))
        else:
            yy=pos[n][1]-9;w=d.width(s,16,S(550))+26
            def c():
                d.add(f'<path d="M{pos[n][0]+(12 if not n else 20):.0f} {yy}H{W-w:.0f}" stroke="{t["at"]}" stroke-dasharray="3 5"/>');pill(d,W,yy-17,s,t["p2"],t["at"],16,34,"end",t["at"])
            grp(d,"up",.9+n*.6,c)
    if not ph: d.text(0,H-6,"2 vague words found",15,M(),t["mu"])
def localops(d,t,W,H,ph):
    L=[("info","checkout started"),("warn","payment-api is slow"),("error","database pool is full"),("info","retrying payment")];lw=W*.57 if not ph else W;lh=33
    rect(d,0,0,lw,lh*4+14,t["p2"],12,t["line"])
    for i,(a,b) in enumerate(L):
        y=7+i*lh;er=a=="error"
        if er:rect(d,6,y,lw-12,lh,t["ws"],7)
        d.text(16,y+22,a,14.5,M(600),t["wa"] if er else (t["data"] if a=="info" else t["mu"]));d.text(66,y+22,b,14,M(),t["wa"] if er else t["lead"],ls=-.35)
    X,Y=(lw+20,2) if not ph else (0,lh*4+30)
    def res():
        pill(d,X,Y,"Critical",t["wa"],"#ffffff" if t["bg"]!="#0a0a0b" else "#1c0500",16,32)
        d.text(X,Y+58,"Likely cause",14.5,M(),t["mu"]);e=d.para(X,Y+82,"Too many open database connections",17.5,S(580),t["tx"],W-X,23)
        if not ph:pass
    grp(d,"up",.8,res)
def radar(d,t,W,H,ph):
    d.css+="@keyframes sp{to{transform:rotate(360deg)}}.sp{animation:sp 5s linear infinite}@keyframes bl{0%,100%{opacity:.2}5%,45%{opacity:1}}.bl{animation:bl 5s linear infinite}"
    r=84 if not ph else 64;cx,cy=(W/2 if ph else r+1),(H/2 if not ph else r)
    d.add(f'<g transform="translate({cx:.0f} {cy:.0f})"><circle r="{r}" fill="{t["p2"]}" stroke="{t["l2"]}"/>'+"".join(f'<circle r="{r*q:.0f}" fill="none" stroke="{t["line"]}" stroke-width="1.4"/>' for q in(.33,.66))+f'<path d="M{-r} 0H{r}M0 {-r}V{r}" stroke="{t["line"]}"/>')
    a=math.radians(-55);d.add(f'<g class="sp"><path d="M0 0L{r*math.cos(a):.1f} {r*math.sin(a):.1f}A{r} {r} 0 0 1 {r} 0Z" fill="{t["ac"]}" opacity=".32"/><path d="M0 0H{r}" stroke="{t["at"]}" stroke-width="2"/></g>')
    for q,v in((-150,.7),(-28,.5),(70,.76)):d.add(f'<circle class="bl" style="animation-delay:{(q%360)/360*5:.2f}s" cx="{r*v*math.cos(math.radians(q)):.0f}" cy="{r*v*math.sin(math.radians(q)):.0f}" r="5.5" fill="{t["at"]}"/>')
    d.add("</g>");X,Y,w=(2*r+26,H/2-85,W-2*r-26) if not ph else (0,2*r+18,W)
    for i,(s,v) in enumerate((("AI and data, Tangier",.92),("Python, Casablanca",.64),("Data analysis, remote",.78))):
        def row():
            y=Y+i*59;rect(d,X,y,w,50,t["p2"],10,t["line"]);d.text(X+14,y+22,s,16.5,S(500),t["tx"]);rect(d,X+14,y+33,w-28,6,t["line"],3);rect(d,X+14,y+33,(w-28)*v,6,t["ac"] if t["bg"]=="#0a0a0b" else "#8fbf14",3)
        grp(d,"up",.3+i*.3,row)
P=[("SentimentAI","NLP and MLOps","Classifies customer reviews in English, French and Darija as positive, neutral or negative.",["XLM-RoBERTa","FastAPI","MLflow"],"Team project",sentiment,186,250),
("Fraud detection","Big data","Scores bank payments as they arrive and raises an alert. Built on 1.85M simulated payments.",["Kafka","Spark","XGBoost"],"Team project",fraud,196,196),
("AI Studio","AutoML","Turns a CSV into a trained model. An assistant plans, you approve. I built the assistant.",["FastAPI","Ollama","MLflow"],"Team project",studio,184,240),
("ReqMind AI","NLP","Finds vague wording and duplicates in software requirements, and explains each flag.",["DeBERTa-v3","Streamlit"],"School project",reqmind,136,170),
("LocalOps AI","LLMOps","Reads production logs, rates severity and finds the likely cause, on one local GPU.",["Qwen 1.5B","QLoRA","FastAPI"],"",localops,146,268),
("Stage Radar","Automation","Collects internship offers in Morocco every morning and scores them for each user.",["React","Supabase"],"",radar,176,316)]
def card(i,th,ph):
    n,cat,desc,tg,team,fn,hd,hp=P[i];t=T[th];W=360 if ph else 880;m=20 if ph else 32;fp=16 if ph else 24
    d=Doc(W,0,f"{n}. {desc} {', '.join(tg)}. {team+'. ' if team else ''}The demo is an example.");d.css=BASE;tw=W-2*m if ph else 300
    y=m+14;d.add(f'<circle cx="{m+4}" cy="{y-5}" r="4" fill="{t["ac"]}" stroke="{t["at"]}" stroke-width="{0 if th=="dark" else 1}"/>');d.text(m+17,y,cat+(", "+team.lower() if team else ""),14.5,M(),t["mu"],ls=-.2)
    y+=42 if ph else 46;d.text(m-1,y,n,32 if ph else 36,S(620),t["tx"],ls=-1.3)
    y=d.para(m,y+(32 if ph else 35),desc,17 if ph else 17.5,S(420),t["lead"],tw,25)
    y=tags(d,m,y+20,tg,t,tw,14)
    if ph: fx,fy,fw,fh=m-6,y+20,W-2*m+12,hp+2*fp;H=fy+fh+m-6
    else: H=max(y+m,hd+2*fp+2*24);fx,fw=364,W-364-24;fh=H-48;fy=24
    d.defs.append(f'<pattern id="dt" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{t["l2"]}" fill-opacity=".7"/></pattern>')
    rect(d,fx,fy,fw,fh,t["bg"],14);rect(d,fx,fy,fw,fh,"url(#dt)",14,t["line"])
    dh=hp if ph else hd;d.add(f'<g transform="translate({fx+fp:.0f} {fy+(fh-dh)/2:.0f})">');fn(d,t,fw-2*fp,dh,ph);d.add("</g>")
    d.b.insert(0,f'<rect x=".5" y=".5" width="{W-1}" height="{H-1:.0f}" rx="20" fill="{t["panel"]}" stroke="{t["line"]}"/>')
    d.save(f'p{i}-{th}{"-phone" if ph else ""}.svg',H+14)
def runs(d,x,y,*parts):
    for s,size,f,c,ls in parts: x+=d.text(x,y,s,size,f,c,ls=ls)
    return x
def activity(th,ph,data):
    """Contributions by month, best month in lime, with the streak, days with a commit and busiest day."""
    t=T[th];W=360 if ph else 880;n=data["total_contributions"];cs=data["current_streak"]["length"];ls=data["longest_streak"]["length"]
    months=data["monthly"][-12:];best=max(months,key=lambda m:m["total"]);top=max(best["total"],1)
    note="current streak, and the longest" if cs>=ls and cs>0 else f"current streak, longest {ls}"
    d=Doc(W,0,f"{n:,} contributions in the last 12 months. {cs}-day streak, longest {ls}. {data['active_days']} days with a commit, {data['best_day']['count']} on the busiest day.")
    d.css=BASE+"@keyframes u{from{transform:scaleY(0)}to{transform:scaleY(1)}}.u{transform-box:fill-box;transform-origin:bottom;animation:u .8s cubic-bezier(.2,.7,.2,1) both}"
    m=20 if ph else 32
    x1,cap,tit,big,base,maxh,gap,lab=(340,34,76,38,258,120,5,11) if ph else (596,46,96,46,278,132,10,12.5)
    H=462 if ph else 330;hi=t["ac"] if th=="dark" else "#8fbf14"
    rect(d,.5,.5,W-1,H-1,t["panel"],20,t["line"])
    d.add(f'<circle cx="{m+4}" cy="{cap-5}" r="4" fill="{t["ac"]}" stroke="{t["at"]}" stroke-width="{0 if th=="dark" else 1}"/>');d.text(m+17,cap,"Last 12 months on GitHub",14.5,M(),t["mu"],ls=-.2)
    grp(d,"up",0,lambda:runs(d,m-1,tit,(f"{n:,}",big,S(620),t["tx"],-1.4),(" ",big*.75,S(620),t["tx"],0),("contributions",big*1.05,IT,t["at"],-.6)))
    bw=(x1-m-gap*(len(months)-1))/len(months)
    for i,q in enumerate(months):
        lead=q is best;h=max(4,round(q["total"]/top*maxh));x=m+i*(bw+gap)
        fill=hi if lead else t["l2"] if i==len(months)-1 or not q["total"] else t["tx"]
        rect(d,x,base-h,bw,h,fill,min(5,h/2),a=f'class="u" style="animation-delay:{.2+i*.05:.2f}s"')
        d.text(x+bw/2,base+22,MONTHS[int(q["month"][5:])-1],lab,M(),t["mu"],anchor="middle")
        grp(d,"up",.6+i*.05,lambda:d.text(x+bw/2,base-h-9,f'{q["total"]:,}',lab,M(550 if lead else 450),t["at"] if lead else t["mu"],anchor="middle"))
    B=S(620);z=30 if ph else 36
    side=[([(str(cs),z,B,t["tx"],-1),(" ",z*.75,B,t["tx"],0),("day" if cs==1 else "days",z*1.05,IT,t["at"],-.4)],note),
          ([(str(data["active_days"]),z,B,t["tx"],-1),(f" / {len(data['days'])}",z,S(420),t["mu"],-1)],"days with a commit"),
          ([(str(data["best_day"]["count"]),z,B,t["tx"],-1)],"on the busiest day")]
    for i,(num,small) in enumerate(side):
        def row():
            if ph: y=338+i*48;runs(d,m,y,*num);d.text(x1,y-2,small,14.5,S(420),t["lead"],anchor="end")
            else: y=88+i*88;runs(d,646,y,*num);d.text(647,y+25,small,15,S(420),t["lead"])
        grp(d,"up",.5+i*.12,row)
        if ph: rect(d,m,303+i*48,x1-m,1,t["line"])
        elif i<2: rect(d,647,131+i*88,W-m-647,1,t["line"])
    d.save(f'activity-{th}{"-phone" if ph else ""}.svg',H+14)
if __name__=="__main__":
    data=load()
    for th in T:
        button("b-portfolio","Portfolio",th,1);button("b-linkedin","LinkedIn",th,0);button("b-email","Email",th,0)
        for ph in(0,1):
            hero(th,ph);title("t-work","Featured","projects","",th,ph);activity(th,ph,data)
            for i in range(6):card(i,th,ph)
