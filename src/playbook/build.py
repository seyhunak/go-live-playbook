"""Builds build/playbook.html, which render.js prints to PDF. Run from the repo root."""
import html, json, math, os, re, sys
sys.path.insert(0,'src/example'); sys.dont_write_bytecode=True
import go_live as gl
INK,MUT,LINE,SOFT='#141a26','#566072','#d5dae3','#f2f4f8'
AG,HU='#0b5563','#e8590c'; AGS,HUS='#e2f0f3','#fdeadf'; S1,S2='#a3adbd','#2f3a4f'

def fo(x,y,w,h,t,cls=''):
    return f'<foreignObject x="{x}" y="{y}" width="{w}" height="{h}"><div xmlns="http://www.w3.org/1999/xhtml" class="fo {cls}" style="height:{h}px"><span>{t}</span></div></foreignObject>'
def box(x,y,w,h,t,fill,stroke,cls=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'+fo(x+5,y+2,w-10,h-4,t,cls)
def tx(x,y,t,a='start',s=11.5,f=INK,w=400): return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{s}" fill="{f}" font-weight="{w}">{t}</text>'
def ln(x1,y1,x2,y2,c=MUT,w=1.4): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" marker-end="url(#a)"/>'
def path(d,c=MUT,w=1.4): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" marker-end="url(#a)"/>'
def dia(x,y,r,f=HU,t=''): return f'<path d="M{x} {y-r}L{x+r} {y}L{x} {y+r}L{x-r} {y}Z" fill="{f}"/>'+(tx(x,y+4,t,'middle',11,'#fff',700) if t else '')
DEFS=f'<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8Z" fill="{MUT}"/></marker></defs>'
def svg(h,c,label,w=674): return f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(label)}">{DEFS}{c}</svg>'
def fig(title,s,cap=''): return f'<figure><figcaption class="ft">{title}</figcaption>{s}'+(f'<div class="cap">{cap}</div>' if cap else '')+'</figure>'
def bar(x,y,w,h,f):
    r=min(4,w/2); return f'<path d="M{x} {y}H{x+w-r}Q{x+w} {y} {x+w} {y+r}V{y+h-r}Q{x+w} {y+h} {x+w-r} {y+h}H{x}Z" fill="{f}"/>'
def table(head,rows,widths,cls=''):
    c=''.join(f'<col style="width:{w}%">' for w in widths)
    o=f'<table class="{cls}"><colgroup>{c}</colgroup><thead><tr>'+''.join(f'<th scope="col">{h}</th>' for h in head)+'</tr></thead><tbody>'
    for r in rows: o+=f'<tr><th scope="row">{r[0]}</th>'+''.join(f'<td>{v}</td>' for v in r[1:])+'</tr>'
    return o+'</tbody></table>'
P=[]
def page(body,sec=''):
    n=len(P)+1
    P.append(f'<section class="page"><div class="body">{body}</div><footer><span>Go-live playbook</span><span>{sec}</span><span>{n}</span></footer></section>')
def h1(i,t): return f'<h1 id="s{i}">{i}. {t}</h1>'
load=lambda f: json.load(open(f,encoding='utf-8'))
A=load('src/content/controls.json')
sup=lambda t: re.sub(r'\{([\d,]+)\}',r'<sup>\1</sup>',t)
STYLE={'q':(SOFT,'#b9c1ce',''),'p':('#fff',S1,''),'m':('#fff',INK,''),'r':(AGS,AG,''),'d':(HUS,HU,''),'s':(AG,AG,'w'),'a':(S2,S2,'w b')}
def diagram(a):
    """Draws the nodes and edges that the slide deck also uses."""
    s=''
    for x,y,w,h,k,t in a['nodes']:
        if k=='g': s+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="none" stroke="{S1}" stroke-width="1.2" stroke-dasharray="4 4"/>'
    for e in a['edges']:
        pts=e if not isinstance(e[-1],str) else e[:-1]
        d='M'+'L'.join(f'{x} {y}' for x,y in pts)
        s+=path(d).replace('/>',' marker-start="url(#a)"/>') if isinstance(e[-1],str) else path(d)
    for x,y,w,h,k,t in a['nodes']:
        if k!='g': f,st,c=STYLE[k]; s+=box(x,y,w,h,t,f,st,c)
    for x,y,t in a['labels']: s+=tx(x,y,t,s=12,f=MUT)
    return svg(a['h'],s,a['name']+': '+a['tag']+'. '+' '.join(a['how']))
def num(v,u,whole=False,dp=1): return (f'{v:.0f}' if whole else f'{v:.{dp}f}')+u
def chart(c,left=214,width=370):
    S=c['series']; two=len(S)>1; bh=11 if two else 17; gap=(len(S)*bh+9) if two else 25; dp=c.get('dp',1); wh=all(float(v).is_integer() for r in c['values'] for v in r)
    s=''; y=0; k=width/c['max']
    if two:
        for i,n in enumerate(S): s+=f'<rect x="{left+i*190}" y="0" width="11" height="11" rx="2" fill="{[S1,AG][i]}"/>'+tx(left+17+i*190,10,n,s=12)
        y=22
    y0=y
    for j,l in enumerate(c['labels']):
        s+=tx(left-10,y+(len(S)*bh)/2+4,l,'end',12.3)
        for i in range(len(S)):
            v=c['values'][i][j]; f=[S1,AG][i] if two else (AG if j in c['hi'] else S1); yy=y+i*(bh+1)
            s+=bar(left,yy,v*k,bh,f)+tx(left+v*k+7,yy+bh-1.5 if two else yy+13,num(v,c['unit'],wh,dp),w=700,s=11.4 if two else 11.8)
        y+=gap
    s+=f'<line x1="{left}" y1="{y0-3}" x2="{left}" y2="{y-6}" stroke="{MUT}"/>'
    return svg(y-4,s,c['title']+'. '+' '.join(f"{l}: "+', '.join(f'{n} {num(c["values"][i][j],c["unit"],wh,dp)}' for i,n in enumerate(S))+'.' for j,l in enumerate(c['labels'])))
def pseudo(L): return '<pre class="code">'+re.sub(r'(#.*)',r'<i>\1</i>',html.escape('\n'.join(L),quote=False))+'</pre>'
ul=lambda L: '<ul>'+''.join(f'<li>{t}</li>' for t in L)+'</ul>'
KEY='<div class="key wrap">'+''.join(f'<span><i style="background:{f};border:1.3px solid {s}"></i>{t}</span>' for f,s,t in [('#fff',INK,'Your AI agent'),('#fff',S1,'Ordinary code'),(HUS,HU,'A person decides'),(AGS,AG,'Rules and evidence')])+'</div>'
GROUPS=[('Is it good enough?','Before launch',[1,2,3]),('How much can go wrong?','At launch',[4,5]),('Would you notice?','While it runs',[6,7]),('Can you go back?','When something changes',[8,9])]
LEVELS=[('0. Shadow','Works beside the team, and nobody uses its answers','q'),('1. Assisted','Prepares each case, and a person checks every one','d'),('2. Tiered','Finishes easy cases, and a person takes the rest','p'),('3. Sampled','Acts within set limits, and a person checks a sample','p')]
rows,rules=gl.load('src/example/log.csv','src/example/rules.json'); RES=gl.decide_all(rows,rules); need=gl.cases_needed
pct=lambda v,d=1: f'{100*v:.{d}f}%'

# ---------- 1 cover: the nine diagrams, drawn small
W='#fff'; fnt='style="font-family:Archivo"'
s=''
for i,a in enumerate(A):
    k=.292; ox=60+i%3*238; oy=470+i//3*176; dy=(118-a['h']*k)/2
    g=''
    for e in a['edges']: g+='<path d="M'+'L'.join(f'{x} {y}' for x,y in e)+f'" fill="none" stroke="{W}" stroke-width="5"/>'
    for x,y,w,h,t,_ in a['nodes']:
        f=HU if t=='d' else W if t in 'ra' else AG
        g+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{f}" stroke="{HU if t=="d" else W}" stroke-width="7"/>'
    s+=f'<g transform="translate({ox} {oy+dy:.1f}) scale({k})">{g}</g><text x="{ox}" y="{oy+138}" font-size="15" font-weight="600" fill="{W}" {fnt}>{a["n"]}. {a["name"]}</text>'
P.append(f"""<section class="page cover"><svg viewBox="0 0 794 1123" width="794" height="1123" aria-hidden="true">{s}</svg>
<div class="ct"><h1>The<br>go-live<br>playbook</h1><p>Four levels of freedom for an AI agent, and nine controls that decide when it moves up or down</p></div>
<div class="cb"><span><i class="d"></i>A person decides</span><span class="r">December 2026</span></div></section>""")

# ---------- 2 summary
assert round(gl.highest(2,300)*1000)==21
toc=[('Start here',[('levels','The four levels',3),('map','Find your control',4)]),('The nine controls',[(f's{a["n"]}',f'{a["n"]}. {a["name"]}',4+a['n']) for a in A]),('Decide and run',[('side','Side by side',14),('move','Moving up and down',15),('types','One agent, several levels',16),('size','How many cases are enough',17),('ex','Decide from a log',18),('plan','Ten weeks, three decisions',19),('ck','Checklist',20),('src','Sources',21)])]
page(f"""<h1 class="plain">The short version</h1>
<p class="lead">An agent runs beside your team for 300 cases and makes two errors. That is 0.7%, and your limit is 1%. Is it ready? Not yet: on that evidence, the true error rate could still be about 2.1%.</p>
<p>Many teams treat going live as one decision on one day. It works better as a series of small ones. The agent earns more freedom one level at a time, for one type of case at a time, and it can lose that freedom again. This playbook covers the four levels, the nine controls around them, and how each control fails.</p>
<h2>Five rules</h2>
<ol class="rules">
<li><b>Write the pass mark first.</b> After the results, every number looks close enough.</li>
<li><b>Decide for each type of case.</b> A good average can hide one bad type.</li>
<li><b>Count the cases as well as the errors.</b> No errors in 60 cases can still mean 1 in 20.</li>
<li><b>Limit the damage in code.</b> You will not catch every mistake, so make each one affordable.</li>
<li><b>Practice going back.</b> A rollback nobody has tried is a hope, not a plan.</li></ol>
<div class="two"><div><h2>Who this is for</h2><p>People who decide whether an AI agent may work alone: product and operations leads, engineers, risk and compliance teams.</p><h2>How to use it</h2><p>Start with the levels on <a href="#levels">page 3</a>. Each control then has one page with a diagram, pseudocode, evidence and common failures. <a href="#ex">Page 18</a> has a program that decides from a log.</p>
<h2>How to read the diagrams</h2>{KEY}<p class="small">Orange marks a decision by a person.</p></div>
<nav class="tight">"""+''.join(f'<h2>{g}</h2>'+''.join(f'<a href="#{i}"><span>{t}</span><span>{p}</span></a>' for i,t,p in L) for g,L in toc)+'</nav></div>','Summary')

# ---------- 3 levels
s=''
for i,(t,b,k) in enumerate(LEVELS):
    x=i*172; f,st,c=STYLE[k]; y=66-i*22; s+=box(x,y,158,76,f'<b>{t}</b><br>{b}',f,st,'s')
    if i<3: s+=path(f'M{x+158} {y+24}H{x+165}V{y+10}H{x+172}')
s+=path('M595 76V166H79V142',HU,1.6).replace('/>',' stroke-dasharray="5 4"/>')+'<rect x="186" y="156" width="302" height="20" fill="#fff"/>'+tx(337,170,'Too many errors, or anything new: back down','middle',12,HU,650)
page(f"""<h1 id="levels">The four levels</h1>
<p class="lead">“Live” is not one state. An agent can help for months without ever working alone. Name the level, and everyone knows who is checking what.</p>
{fig('Each level gives the agent more freedom',svg(180,s,'Shadow, assisted, tiered and sampled. Too many errors or anything new sends the agent back down.'),'At the first two levels, a person sees every case. At the last two, some go ahead unseen.')}
{table(['Level','What a person does','What it needs before it moves up'],[
['0. Shadow','All the work, as today','Enough live cases to show that the error rate is within the limit'],
['1. Assisted','Checks and signs every case','The same proof on new cases, and reviewers who catch planted errors'],
['2. Tiered','Takes the hard cases, and samples the easy ones','Random samples within the limit, and a rollback that was tried'],
['3. Sampled','Checks a random sample','Nothing. It stays only while the samples stay within the limit']],[17,36,47])}
<h2>Actions that cannot be undone</h2>
<p>Set a top level for each type of case before you start. If an action cannot be undone and a mistake would hurt somebody, the top level is Assisted. No amount of good results changes that, because results tell you how often it goes wrong and not how bad it is when it does.</p>
{table(['Action','Example','Top level'],[
['Read or sort','Label an email, find an order','Sampled'],
['A change you can reverse','Add a note, change an address','Sampled, within limits'],
['A small cost you can bear','A refund under $50','Sampled, with a limit per hour and per day'],
['A change you cannot reverse','A large payment, a deletion, a legal notice','Assisted']],[29,38,33])}
<h2>Three common shortcuts</h2>
<ul><li><b>From demo to live.</b> A demo shows that it can work once. Shadow shows how often it does.</li>
<li><b>From Assisted to Sampled.</b> Tiered is where you learn which cases are really easy.</li>
<li><b>Assisted in name only.</b> If people approve in seconds, the agent is already working alone.</li></ul>
<p class="small">The levels and the top levels are this playbook’s recommendations. Some laws and contracts require a person, whatever the results say.</p>""",'The four levels')

# ---------- 4 map
s=''
for i,(q,b,L) in enumerate(GROUPS):
    x=i*172; s+=f'<rect x="{x}" y="4" width="158" height="52" rx="5" fill="{AG}"/>'+fo(x+4,6,150,48,f'<b>{q}</b><br>{b}','w s')+(ln(x+158,30,x+172,30) if i<3 else '')
    for j,n in enumerate(L): s+=box(x+4,68+j*40,150,33,f'{n}. {A[n-1]["name"]}',*STYLE['p'])
page(f"""<h1 id="map">Find your control</h1>
<p class="lead">The nine controls answer four questions. You need an answer to all four before any case goes ahead without a person.</p>
{fig('Four questions, nine controls',svg(186,s,'Is it good enough: written pass mark, shadow run, case types. How much can go wrong: small first release, hard limits. Would you notice: random sample, stop rule. Can you go back: rollback, change control.'))}
<h2>Start from what you hear</h2>
{table(['What people say','Start with','What to ask'],[
['“The results look good”','1. Written pass mark','Good compared with what, and who wrote it down?'],
['“It scored 98% on the test set”','2. Shadow run','How does it do on this month’s cases?'],
['“The error rate is under 1%”','3. Case types','For which type is it worst?'],
['“Let’s switch it on on Monday”','4. Small first release','For how many cases, and who picks them?'],
['“It would never do that”','5. Hard limits','What stops it if it does?'],
['“Nobody has complained”','6. Random sample','Who has looked at the cases that seemed fine?'],
['“It was just a bad week”','7. Stop rule','How many errors would make us stop?'],
['“We can always go back”','8. Rollback','When did we last try?'],
['“It’s only a newer model”','9. Change control','Which cases used to work and now fail?']],[31,25,44])}
<h2>If you can only do three</h2>
<ul><li><b>A written pass mark (1),</b> because it costs nothing and settles most arguments.</li>
<li><b>Hard limits (5),</b> because they still work when every other control has failed.</li>
<li><b>A rollback you have tried (8),</b> because you will need it on a bad day, not a good one.</li></ul>
<h2>Who should decide</h2>
<ul><li><b>The owner of the damage,</b> who answers for a mistake, decides on moving up.</li>
<li><b>Anyone on the team</b> can ask for a stop, and one named person can order it.</li>
<li><b>The owner of the savings</b> gives advice, and does not decide alone.</li></ul>
<div class="call"><b>Controls are not levels.</b> The level says how much the agent may do alone. The controls say how you know, and what happens when you are wrong. All nine apply from Tiered upwards.</div>""",'Find your control')

# ---------- 5 to 13, one page each
for a in A:
    page(f"""<div class="arch"><div class="kick">{a['where']}</div>"""+h1(a['n'],a['name'])+f"""
<p class="lead">{a['lead']}</p>
{fig(a['tag'],diagram(a))}
<div class="two wide"><div><h2>How it works</h2><ol>{''.join(f'<li>{t}</li>' for t in a['how'])}</ol></div>
<div><h2>Use it when</h2>{ul(a['use'])}<h2>Be careful when</h2>{ul(a['avoid'])}</div></div>
{pseudo(a['code'])}
{fig(a['chart']['title'],chart(a['chart']),sup(a['chartsrc']))}
<p>{sup(a['evidence'])}</p>
{table(['How it fails','What to do'],a['fail'],[38,62])}</div>""",a['name'])

# ---------- 14 side by side
page(f"""<h1 id="side">Side by side</h1>
<p class="lead">The first three tell you whether to start. The next two limit what a mistake can cost. The last four keep the agent honest once it runs.</p>
{table(['Control','When','Who owns it','What it takes','What it stops','How it usually fails'],[[f"{a['n']}. {a['name']}",a['when'],a['owner'],a['takes'],a['stops'],a['weak']] for a in A],[18,15,16,17,17,17],'cmp')}
<p class="small">Typical cases, judged by this playbook. Not measurements.</p>
<h2>Which controls each level needs</h2>
{table(['Level','Needed before you enter it','What often goes wrong'],[
['0. Shadow','Pass mark (1), case types (3)','The agent can still send or change something'],
['1. Assisted','Shadow run (2), change control (9)','Reviewers approve without reading'],
['2. Tiered','Small release (4), limits (5), sample (6), stop rule (7), rollback (8)','“Easy” is decided by the agent itself'],
['3. Sampled','All nine, each tried at least once','The sample quietly shrinks']],[17,46,37])}
<h2>Pairs that only look safe</h2>
{table(['Pair','Why to be careful'],[
['A stop rule and a tiny sample','With 20 cases a week, a fivefold rise in errors goes unnoticed in most weeks.'],
['A rollback and a team that has moved on','The switch works, but nobody is left to do the work.'],
['A limit per case and none per day','A thousand small mistakes pass, one by one.'],
['A great shadow run and a new model','The results belong to the old version.']],[38,62])}""",'Side by side')

# ---------- 15 moving
page(f"""<h1 id="move">Moving up and down</h1>
<p class="lead">Moving up should be slow and need proof. Moving down should be fast and need only a reason. It is easy to end up with the opposite.</p>
<h2 class="first">Three answers, never two</h2>
{table(['Decision','When','What happens next'],[
['Promote','Enough random cases show that the error rate is within the limit, and there was no serious error','One level up, for this type only. Start counting again'],
['Hold','The evidence is not enough either way, or the type is at its top level','Stay, and collect the missing number of cases'],
['Roll back','One serious error, an error rate clearly above the limit, or a new version','Down, the same day. Find the cause before you count again']],[16,48,36])}
<p>“Hold” is the answer people forget. A result that is not good enough to promote is not proof of a bad agent. It often means that you have too few cases.</p>
<h2>What counts as serious</h2>
<p>Write the list before launch, with examples. A serious error is one that you would not accept even once in 1,000 cases:</p>
<ul><li>money sent to the wrong person, or private data shown to somebody else</li>
<li>advice that could injure someone, or that breaks a law</li>
<li>an action that the agent was told never to take</li>
<li>an error that it hid, or reported as done</li></ul>
<h2>What moves an agent down, even with good results</h2>
{table(['What changed','Go back to','Why'],[
['A new model, prompt or tool','Assisted','Past results belong to the old version'],
['A new policy or price list','Assisted, for the types it touches','The right answers have changed'],
['A new type of case','Shadow, for that type','You have no results at all'],
['The weekly sample was missed twice','One level down','You no longer know the error rate'],
['The people who could take over have left','One level down','There is no way back from here']],[36,30,34])}
<h2>What is not a reason to move up</h2>
<ul><li><b>The date.</b> A deadline does not add a single checked case.</li>
<li><b>The backlog.</b> It is a reason to add people, or to start with an easier type.</li>
<li><b>Silence.</b> Customers often do not notice errors, or do not report them.</li></ul>
<div class="call"><b>Make going back normal.</b> If a rollback means a crisis meeting, people will avoid it. Treat it like a fuse: it did its job, now find out why.</div>
<p class="small">These rules are this playbook’s recommendations.</p>""",'Moving up and down')

# ---------- 16 several levels
s=''
types=list(RES)
for j,t in enumerate(types):
    y=22+j*27; r=RES[t]; s+=tx(0,y+15,t,s=12.6,w=650)
    top=rules['types'][t]['top']
    for i in range(4):
        x=150+i*131; on=i==r['to']; f,st=(AG,AG) if on else ((SOFT,'#d5dae3') if i<=top else ('#fff','#e6e9ef'))
        s+=f'<rect x="{x}" y="{y}" width="125" height="21" rx="4" fill="{f}" stroke="{st}"'+('' if i<=top else ' stroke-dasharray="3 3"')+'/>'
        if on: s+=tx(x+62,y+15,{'PROMOTE':'moved up','HOLD':'stays','ROLL BACK':'moved down'}[r['decision']],'middle',11.6,'#fff',650)
        elif i>top: s+=tx(x+62,y+15,'not allowed','middle',11,MUT)
for i,(t,_,_) in enumerate(LEVELS): s+=tx(150+i*131+62,12,t,'middle',12,MUT,650)
page(f"""<h1 id="types">One agent, several levels</h1>
<p class="lead">Ask “which cases may it handle alone?” and not “is the agent live?”. One agent can work alone on order status and still be in shadow for cancellations.</p>
{fig('An invented shop’s agent, after one round of decisions',svg(186,s,'Levels per case type: '+'. '.join(f'{t}: {gl.LEVELS[RES[t]["to"]]}' for t in types)),'From the example on page 18. Dashed boxes are above the top level for that type.')}
<h2>Choose types that people recognize</h2>
<ul><li><b>Split by harm first,</b> then by difficulty. A small refund and a large refund are different types, even if the work is the same.</li>
<li><b>Keep it to four to eight.</b> Each type needs its own cases, so every split makes you wait longer.</li>
<li><b>Let code decide the type</b> from facts such as the amount or the form used. If the agent picks its own type, it picks its own level.</li></ul>
<h2>Which type goes first?</h2>
{table(['Look for','Why','Example'],[
['Many cases a week','You reach the number you need in days, not months','Order status'],
['A mistake is cheap and visible','You find out quickly, and can put it right','Invoice copy'],
['The right answer is clear','Two people would agree on it','Address change'],
['People find it dull','They will be glad to hand it over','All three']],[30,46,24])}
<h2>What to do with rare types</h2>
<p>A type with ten cases a month needs about 30 months to show an error rate below 1%. You have three honest choices: accept a higher limit, add old cases with known answers, or leave the type with people. For ten cases a month, the last one is usually cheapest.</p>
<h2>Show it on one page</h2>
<p>Keep one table that everyone can see, with a row for each type: its level, its top level, its limit, the owner, the date of the last decision and the reason. When somebody asks whether the agent is live, send the table.</p>
<div class="call"><b>Watch the mix.</b> If the share of hard cases grows, the overall error rate rises although nothing got worse. If easy cases grow, it falls although nothing got better. Compare each type with itself.</div>""",'One agent, several levels')

# ---------- 17 sizes
assert [need(x) for x in (.05,.02,.01)]==[59,149,299] and math.ceil(299/10)==30
def ever(p,limit,step,looks):
    """Chance of passing at least once when you check after every batch."""
    st={0:1.0}; out=0
    for t in range(1,looks+1):
        nw={}
        for e,q in st.items():
            for j in range(26): nw[e+j]=nw.get(e+j,0)+q*math.comb(step,j)*p**j*(1-p)**(step-j)
        st={}
        for e,q in nw.items():
            if gl.at_most(e,step*t,limit)<=.05: out+=q
            else: st[e]=q
    return out
L10,L20=ever(.01,.01,100,10),ever(.01,.01,100,20); assert round(100*L10)==10 and round(100*L20)==14
pw=lambda k,p: f'{100*gl.at_most(k,need(.01,k),p):.0f}%'
assert [pw(0,.005),pw(0,.001),pw(3,.0025)]==['22%','74%','87%']
for n,k in ((50,3),(100,4),(200,6)): assert 1-gl.at_most(k-1,n,.01)<.02
assert [round(100*(1-gl.at_most(k-1,n,.05))) for n,k in ((20,2),(50,3),(100,4),(200,6))]==A[6]['chart']['values'][0]
page(f"""<h1 id="size">How many cases are enough?</h1>
<p class="lead">Often more than you expect. A small clean sample feels like proof, but it only rules out the worst.</p>
<h2 class="first">Cases you need before you can say “below the limit”</h2>
{table(['Your limit','No errors found','1 error','2 errors','3 errors'],[[pct(x,1).replace('.0%','%')]+[f'{need(x,e):,}' for e in range(4)] for x in (.05,.02,.01,.005)],[24,20,18,19,19],'num')}
<p class="small">Random cases of one type, with 95% confidence, using the exact binomial calculation. The program on page 18 prints this table.</p>
<p>Read it like this: to show that the error rate is below 1%, check 299 random cases and find no errors. If you find one, you need 473 cases in total. With two errors in 300, you are not there.</p>
<h2>The agent must be much better than the limit</h2>
<p>An agent that sits just under your limit will usually fail the test, which leaves little room for bad luck. This is how often an agent passes a 1% limit:</p>
{table(['Its true error rate']+[f'{need(.01,k)} cases, up to {k} error'+'s'*(k>1) if k else '299 cases, no errors' for k in (0,1,3)],[[lab]+[pw(k,p) for k in (0,1,3)] for lab,p in (('0.1%, ten times better',.001),('0.25%, four times better',.0025),('0.5%, twice as good',.005),('1%, exactly at the limit',.01))],[31,21,24,24],'num')}
<p>An agent with half the allowed errors passes the 299-case test only {pw(0,.005)} of the time. So plan for more cases, and allow a few errors. That is fairer to a good agent, and no easier for a bad one.</p>
<h2>Do not keep testing until it passes</h2>
<p>Take an agent whose true error rate is exactly 1%. One test lets it through at most 5% of the time. If you look again after every 100 cases and stop at the first pass, it gets through {100*L10:.0f}% of the time after 10 looks and {100*L20:.0f}% after 20. <b>Fix the number of cases first, and decide once.</b></p>
<h2>What the numbers cannot tell you</h2>
<ul><li><b>They assume random cases.</b> If the team picked them, the table does not apply.</li>
<li><b>They assume that the checker is right.</b> A tired reviewer who misses errors makes the agent look better.</li>
<li><b>They count errors, not harm.</b> One serious error should stop you at any sample size.</li>
<li><b>They describe the past.</b> A new model, a new policy or a new season starts the count again.</li></ul>
<div class="call"><b>Try your own numbers.</b> Two free calculators help here: <a href="https://seyhunakyurek.com/tools/ai-accuracy-proof-calculator">accuracy proof</a> for the number of cases, and <a href="https://seyhunakyurek.com/tools/human-review-staffing-calculator">review staffing</a> for the people who check them.</div>""",'How many cases are enough?')

# ---------- 18 example
pool=[r for r in rows if r['picked']=='random']; bad=sum(r['result']!='ok' for r in pool)
assert (bad,len(pool),pct(bad/len(pool),2))==(11,1690,'0.65%') and [r['decision'] for r in RES.values()]==['PROMOTE','HOLD','ROLL BACK','ROLL BACK','ROLL BACK','HOLD']
WHY={'Order status':'No errors in 320 cases. At most about 0.9%','Address change':'It could still be 2.1%. It needs 328 more clean cases','Invoice copy':'A new version, with only 60 cases so far','Small refund':'At least 2.4%, above the limit','Cancellation':'One serious error, found outside the random sample','Large refund':'It meets the limit, but this is its top level'}
page(f"""<h1 id="ex">Decide from a log</h1>
<p class="lead">This small, real program reads a log of checked cases. For each type it answers: promote, hold or roll back, and why. The shop and its cases are invented.</p>
<pre class="code">git clone https://github.com/seyhunak/go-live-playbook && cd go-live-playbook
python3 src/example/go_live.py            <i># decide for the invented shop</i>
python3 src/example/go_live.py --sizes    <i># how many cases do I need?</i></pre>
<h2>The average says “launch”</h2>
<p>Across all types and versions, there are {bad} errors in {len(pool):,} random cases. That is {pct(bad/len(pool),2)}, comfortably under a 1% limit. On that number alone, everything would go live. Type by type, it looks different:</p>
{table(['Case type','Errors','Limit','Decision','Reason'],[[t,f"{r['errors']} of {r['n']}",f"{r['limit']:.0%}",f"<b>{r['decision'].capitalize()}</b><br><span class='n'>{gl.LEVELS[r['level']]}"+(f" → {gl.LEVELS[r['to']]}" if r['to']!=r['level'] else '')+"</span>",WHY[t]] for t,r in RES.items()],[18,13,9,22,38])}
<p><b>One of six types moves up, and three move down.</b> The five that did not move up each show a different trap:</p>
<ul><li><b>Address change</b> is the case on page 2. It looks fine and is not proven.</li>
<li><b>Invoice copy</b> was clean in 340 cases, but that was the old version. The new one has to start again.</li>
<li><b>Small refund</b> is the bad type that the average was hiding.</li>
<li><b>Cancellation</b> has a clean random sample. The serious error turned up in a case that somebody flagged, and it counts all the same.</li>
<li><b>Large refund</b> passed. It stays with people because the money cannot be called back.</li></ul>
<h2>Use it on your own agent</h2>
<p>Save one row for each checked case, and write one rule for each type:</p>
<pre class="code">id,type,version,picked,result            <i># log.csv</i>
c0001,Order status,v2,random,ok          <i># picked: random or flagged</i>
c0002,Small refund,v2,flagged,error      <i># result: ok, error or serious</i>

"Order status": {{"level": 1, "top": 3, "limit": 0.01}}      <i># rules.json, levels 0 to 3</i></pre>
<pre class="code">python3 src/example/go_live.py --log my-log.csv --rules my-rules.json</pre>
<p class="small">What this example is not: a finished product. It trusts the labels in the log, treats every case as independent, and does not correct for looking many times. Remove personal data from a log before you share it. Use the answer as advice for the person who decides, not as the decision.</p>""",'Decide from a log')

# ---------- 19 plan
steps=[('Weeks 1–2','Pass mark and tests','q'),('Decision 1','Start shadow?','d'),('Weeks 3–5','Shadow','q'),('Decision 2','Start assisted?','d'),('Weeks 6–8','Assisted','q'),('Decision 3','Start tiered?','d'),('Weeks 9–10','Tiered, 5% first','q')]
s=''
for i,(t,b,k) in enumerate(steps):
    x=i*97; f,st,_=STYLE[k]; s+=box(x,4,88,62,f'<b>{t}</b><br>{b}',f,st,'s')+(ln(x+88,35,x+97,35) if i<6 else '')
page(f"""<h1 id="plan">Ten weeks, three decisions</h1>
<p class="lead">A plan for one agent and two or three types of case. The weeks assume about 20 cases of each type a day. With fewer, keep the case numbers and move the dates.</p>
{fig('From a pass mark to the first cases without a person',svg(70,s,'Weeks 1 to 2 pass mark and tests, decision 1, weeks 3 to 5 shadow, decision 2, weeks 6 to 8 assisted, decision 3, weeks 9 to 10 tiered.'))}
{table(['Weeks','What to do','Done when'],[
['1–2. Prepare','Choose the types, limits, top levels and serious errors. Test on old cases','The pass mark is signed, and the agent meets it on old cases'],
['3–5. Shadow','Run beside the team. Settle every difference','Each type has its number of cases, about 300 at 20 a day'],
['6–8. Assisted','People check every case. Plant a few known errors','A new set of cases passes, and reviewers catch planted errors'],
['9–10. Tiered','Release 5% of one type, then 20%. Practice the rollback','Two weekly samples are in, and the way back took minutes']],[18,43,39])}
<h2>Three decision meetings, 30 minutes each</h2>
{table(['Decision','The question','“No” means'],[
['1. Start shadow?','Is the pass mark signed, and is the agent unable to act?','Fix the test set or the access rights'],
['2. Start assisted?','Which types met their limit on live cases?','Those types stay in shadow. The others go on'],
['3. Start tiered?','Are limits, sample, stop rule and rollback all working?','Stay at Assisted. It is already useful']],[21,45,34])}
<p>Bring one page: the table of types, the worst five errors, and the recommendation. Write down who decided, and why.</p>
<h2>If you have one day</h2>
<ol><li>Write the pass mark for one type of case, and have its owner sign it.</li>
<li>List the errors that would stop you after one case.</li>
<li>Name the person who can stop the agent, and a stand-in.</li>
<li>Switch it off for ten minutes, and see who does the work.</li>
<li>Look up which model version is running, and fix it.</li></ol>
<h2>After week ten</h2>
<p>Keep the weekly sample. Move the next type through the same steps. Sampled comes later: wait for at least one full business cycle, such as a month end or a peak season, before any type gets there.</p>
<p class="small">This plan is this playbook’s recommendation. It has not been tested as a method, and ten weeks is a planning figure, not a promise.</p>""",'Ten weeks, three decisions')

# ---------- 20 checklist
ck=lambda t,L: f'<h2>{t}</h2><ul class="ck">'+''.join(f'<li>{x}</li>' for x in L)+'</ul>'
page(f"""<h1 id="ck">Checklist</h1>
<p class="lead">Print this page, and fill it in for one type of case. Tick everything except “Every month” before any case goes ahead without a person.</p>
<div class="two"><div>
{ck('Is it good enough?',['The pass mark was written before the results','Serious errors are listed, with examples','The number of cases was fixed in advance','It passed on live cases, not only on old ones','This type passed by itself'])}
{ck('How much can go wrong?',['Code picks which cases the agent gets','Limits per case, per hour and per day are in code','The agent stops at a limit and calls a person','Actions that cannot be undone need a person'])}
{ck('Can you go back?',['The switch works per type, within minutes','Somebody has tried it this quarter','People still handle some cases by hand','You can list what the agent has already done'])}
</div><div>
{ck('Would you notice?',['Code picks a random sample every week','The checker does not see the agent’s confidence','The stop rule is a number, not a feeling','One named person can stop it, with a stand-in'])}
{ck('When something changes',['The model version is fixed','A new version goes back to Assisted','The full test runs before every change','Cases that used to work are compared'])}
{ck('Every month',['The table of types and levels is up to date','Limits that were raised have been lowered again','No weekly sample was skipped','Somebody has asked what should move down'])}
</div></div>
<div class="call"><b>Our decision for this type:</b><div class="card"><span>Type and top level</span><span>Error limit and number of cases</span><span>We stop at once if</span><span>Who decides</span><span>Who can stop it, and the stand-in</span><span>Next decision on</span></div></div>""",'Checklist')

# ---------- 21 sources
src=[('R. Kaplan and V. Irvin, Likelihood of Null Effects of Large NHLBI Clinical Trials Has Increased over Time, PLOS ONE, 2015.','https://doi.org/10.1371/journal.pone.0132382'),
('A. Wong and others, External Validation of a Widely Implemented Proprietary Sepsis Prediction Model in Hospitalized Patients, JAMA Internal Medicine, 2021.','https://doi.org/10.1001/jamainternmed.2021.2626'),
('J. Buolamwini and T. Gebru, Gender Shades: Intersectional Accuracy Disparities in Commercial Gender Classification, 2018.','https://proceedings.mlr.press/v81/buolamwini18a.html'),
('R. Kohavi and others, Online Experimentation at Microsoft, 2009.','https://ai.stanford.edu/~ronnyk/ExPThinkWeek2009Public.pdf'),
('US Securities and Exchange Commission, press release 2013-222 on the market access rule, 2013.','https://www.sec.gov/news/press-release/2013-222'),
('K. Budzyń and others, Endoscopist deskilling risk after exposure to artificial intelligence in colonoscopy, Lancet Gastroenterology & Hepatology, 2025.','https://doi.org/10.1016/S2468-1253(25)00133-5'),
('L. Chen, M. Zaharia and J. Zou, How is ChatGPT’s behavior changing over time?, 2023.','https://arxiv.org/abs/2307.09009'),
('B. Beyer and others (editors), Site Reliability Engineering, chapter 1, Google, 2016.','https://sre.google/sre-book/introduction/')]
page(f"""<h1 class="plain" id="src">Sources</h1><ol class="src">"""+''.join(f'<li>{t}<br><a href="{u}">{u.replace("https://","").replace("www.","").rstrip("/")}</a></li>' for t,u in src)+"""</ol>
<h2>How far to trust them</h2>
<p>Sources were consulted in December 2026. That means the abstract or the passage with the figures quoted here, not every page. The regulator’s press release (5) was read through a search summary, because its site refused an automated request.</p>
<ul><li><b>None of them tested how to launch an AI agent.</b> They come from medicine, software, trading and face analysis. The step from there to your agent is this playbook’s, not the authors’.</li>
<li><b>Two compare before and after.</b> The heart-trial study (1) and the colonoscopy study (6) cannot rule out other causes.</li>
<li><b>Two are a company’s own experience.</b> The estimate of one third (4) and the 70% of outages (8) are rough figures from the teams themselves.</li>
<li><b>Some are narrow or old.</b> The model comparison (7) used models that have since been replaced, and the figure quoted is one task out of several. The products in the face-analysis study (3) have changed since.</li>
<li><b>They measure different things,</b> so do not compare numbers across pages.</li></ul>
<h2>What is this playbook’s own</h2>
<p>The four levels, the nine controls, the top levels, the ten-week plan and the checklists are recommendations, not findings from these sources. Other people describe similar steps under other names.</p>
<p>The sample sizes and alarm rates on pages 11 and 17 are calculated with standard statistics. The costs on page 9 and the error rates on page 10 are calculated from invented numbers. The pseudocode on pages 5 to 13 is illustrative and has not been run. The program on page 18 has been run and tested, and its data is invented.</p>
<p>Some decisions carry legal duties for human oversight. Check yours with counsel. None of this is legal advice.</p>
<p class="small">This playbook was written with the help of Anthropic’s Claude.</p>
<p class="small"><b>Not affiliated.</b> This is an independent project. It is not affiliated with, sponsored by or endorsed by any organization or project named in it. Names and trademarks belong to their owners.</p>""",'Sources')

CSS=f'''
@page{{size:210mm 297mm;margin:0}}*{{box-sizing:border-box}}
body{{margin:0;font:14px/1.5 "Source Sans 3",sans-serif;color:{INK};-webkit-print-color-adjust:exact}}
.page{{width:794px;height:1122.5px;position:relative;overflow:hidden;break-after:page;background:#fff}}.page:last-child{{break-after:auto}}
.body{{position:absolute;left:60px;right:60px;top:56px;height:1000px}}
footer{{position:absolute;left:60px;right:60px;bottom:28px;display:grid;grid-template-columns:1fr 1fr 1fr;font-size:11.3px;color:{MUT}}}footer span:nth-child(2){{text-align:center}}footer span:last-child{{text-align:right;font-weight:600;color:{INK}}}
h1,h2{{font-family:Archivo,sans-serif;text-wrap:balance}}h1{{font-size:31px;line-height:1.12;font-weight:700;letter-spacing:-.015em;margin:0 0 12px}}
h2{{font-size:16.5px;line-height:1.25;font-weight:650;margin:16px 0 5px}}h2.first{{margin-top:0}}
p{{margin:0 0 9px;text-wrap:pretty}}.lead{{font-size:17px;line-height:1.42;color:#333d50;margin-bottom:13px}}
ul,ol{{margin:0 0 9px;padding-left:18px}}li{{margin-bottom:4px}}sup{{font-size:9px;line-height:0;color:{MUT};margin-left:1px}}
.small,.cap{{font-size:11.6px;line-height:1.42;color:{MUT}}}
figure{{margin:14px 0 13px}}.ft{{font-weight:700;font-size:13.4px;margin-bottom:9px}}.cap{{margin-top:6px}}svg{{display:block;font-family:"Source Sans 3"}}
.fo{{display:flex;align-items:center;justify-content:center;text-align:center;font-size:11.5px;line-height:1.2;color:{INK}}}.fo.b{{font-weight:600;font-size:12px}}.fo.l{{justify-content:flex-start;text-align:left;font-size:12.4px;padding:0 6px}}
table{{border-collapse:collapse;width:100%;table-layout:fixed;font-size:12.6px;line-height:1.36;margin:8px 0 12px}}
thead th{{text-align:left;font-weight:700;vertical-align:bottom;border-bottom:1.6px solid {INK};padding:4px 10px 5px 0}}
tbody th,td{{text-align:left;vertical-align:top;padding:4.6px 10px 4.6px 0;border-bottom:1px solid {LINE}}}tbody th{{font-weight:650}}
.num td,.num thead th:not(:first-child){{text-align:right;font-variant-numeric:tabular-nums}}.num tbody th{{font-weight:400}}
.raci td,.raci thead th:not(:first-child){{text-align:center;padding-right:0}}
.chip{{display:inline-block;font-size:11px;line-height:1;padding:4px 7px;border-radius:4px;border:1px solid {HU};background:#fff}}.chip.h{{background:{HU};color:#fff;font-weight:700}}.chip.g{{background:{AG};border-color:{AG};color:#fff;font-weight:600}}.chip.c{{border-color:transparent;color:{MUT};padding:4px 0}}
.call{{background:{SOFT};border-radius:6px;padding:11px 15px;margin:13px 0}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:0 30px}}
pre{{font:11px/1.45 "JetBrains Mono",monospace;background:{SOFT};border-radius:6px;padding:11px 13px;margin:0 0 8px;white-space:pre}}
.key{{display:flex;gap:18px;margin:4px 0 8px;font-weight:600}}.key i{{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:7px;vertical-align:-1px}}
.rules li{{margin-bottom:7px}}.rules li::marker{{font-weight:700}}
nav a{{display:flex;justify-content:space-between;color:{INK};text-decoration:none;padding:5px 0;border-bottom:1px solid {LINE}}}nav a span:last-child{{font-variant-numeric:tabular-nums;color:{MUT}}}
.ck{{list-style:none;padding:0}}.ck li{{padding-left:22px;position:relative}}.ck li::before{{content:"";position:absolute;left:0;top:4px;width:11px;height:11px;border:1.4px solid {INK};border-radius:2px}}
.src{{font-size:12px;line-height:1.4}}.src a{{color:{AG};text-decoration:none}}
.cover{{background:{AG};color:#fff}}.cover svg{{position:absolute;inset:0}}.ct{{position:absolute;left:60px;top:72px;width:660px}}.ct h1{{font-size:66px;line-height:.96;letter-spacing:-.035em;font-weight:750;margin-bottom:22px}}.ct p{{font-size:21px;line-height:1.35;max-width:520px}}
.cb{{position:absolute;left:60px;right:60px;bottom:44px;display:flex;gap:26px;font-size:14px;align-items:center}}.cb .r{{margin-left:auto}}.cb .d{{display:inline-block;width:11px;height:11px;background:{HU};transform:rotate(45deg);margin-right:9px}}.cb .o{{display:inline-block;width:12px;height:12px;border:3px solid #fff;border-radius:50%;margin-right:8px;vertical-align:-1px}}
'''
CSS+=f'''.fo.w{{color:#fff}}.fo.m,b.m{{font-family:"JetBrains Mono",monospace;font-size:11.5px}}code{{font:.88em "JetBrains Mono",monospace}}pre,code,.fo.m,b.m{{font-variant-ligatures:none}}pre i{{font-style:normal;color:{MUT}}}.code{{font-size:10.6px;line-height:1.42}}'''
CSS+=f'''.fo.s{{font-size:11.6px;line-height:1.25}}.n{{font-weight:400;font-size:11.6px;color:{MUT}}}.plain tbody th{{font-weight:400}}
.stat{{display:grid;grid-template-columns:1fr 1fr;gap:0 30px;margin:4px 0 12px}}.stat div{{display:flex;gap:16px;align-items:center}}.stat b{{font:700 46px/1 Archivo;color:{AG};letter-spacing:-.03em}}
.cases{{font-size:12.4px}}.run{{font-size:11.7px;line-height:1.33}}.run td,.run tbody th{{padding-right:12px}}.tight a{{padding:3.6px 0;font-size:13.2px}}h2+.ck li{{margin-bottom:3px}}
.cb .b{{display:inline-block;width:5px;height:15px;background:#fff;margin-right:10px;vertical-align:-2px}}
.card{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px 18px;margin-top:10px}}.card span{{border-bottom:1.2px solid {S1};padding-bottom:20px;font-size:12px;color:{MUT}}}a{{color:{AG}}}'''
CSS+=f""".kick{{font:650 12.5px Archivo;color:{AG};margin-bottom:4px}}.wrap{{flex-wrap:wrap;gap:6px 16px}}.wide{{grid-template-columns:1.25fr 1fr}}.two h2:first-child{{margin-top:4px}}.key i{{border-radius:3px}}
.cmp{{font-size:12.2px}}.cmp td,.cmp tbody th{{padding-top:5px;padding-bottom:5px}}.tight h2{{margin-top:9px}}.tight h2:first-child{{margin-top:12px}}.tight a{{padding:2.1px 0;font-size:13px}}
.arch h1{{margin-bottom:9px}}.arch .lead{{margin-bottom:10px}}.arch figure{{margin:10px 0 9px}}.arch li{{margin-bottom:2px}}.arch h2{{margin:10px 0 3px}}.arch td,.arch tbody th{{padding-top:3.6px;padding-bottom:3.6px}}.arch table{{margin:5px 0 0}}.arch .cap{{margin-top:4px}}.arch p{{margin-bottom:4px}}.arch pre{{margin:0}}.arch ul,.arch ol{{margin-bottom:4px}}.arch .ft{{margin-bottom:7px}}
.cb .d{{transform:none;border-radius:3px;width:18px}}.two ul{{margin-bottom:4px}}.two li{{margin-bottom:3px}}"""
os.makedirs('build',exist_ok=True)
open('build/playbook.html','w',encoding='utf-8').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The go-live playbook</title><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400..800&family=Source+Sans+3:wght@400..700&family=JetBrains+Mono:wght@400;700&display=block" rel="stylesheet"><style>{CSS}</style></head><body>'+''.join(P)+'</body></html>')
