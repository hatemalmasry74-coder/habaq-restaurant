# usage: python3 monthly_pdf.py -> ../monthly/حباق-التقرير-المالي-والتشغيلي-نوفمبر-2026.pdf
import json,os,subprocess,collections
H=os.path.dirname(os.path.abspath(__file__));os.chdir(H)
M=os.path.join(H,'..','monthly');J=json.load(open(f'{M}/m.json'))
exec(open('lib.py').read())
import plat as _p
plat_bed=_p.getdoc('cost_settings/breakeven_detailed')
G='#2E6B3A';AM='#B7791F';RD='#9B2C2C';BE=J['BE']
N,O,PN,PO,ON,OO=J['N'],J['O'],J['PN'],J['PO'],J['ON'],J['OO']
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
AR={'10':'أكتوبر','11':'نوفمبر'};dar=lambda d:f"{int(d[8:])} {AR[d[5:7]]}"
def kp(items,cols=4): return f'<div class="kgrid" style="grid-template-columns:repeat({cols},1fr)">'+''.join(f'<div class="kpi"><div class="kl">{a}</div><div class="kv" style="color:{c}">{b}</div><div class="ks">{t}</div></div>' for a,b,t,c in items)+'</div>'
def tbl(head,body,cls='t',fs=None,tot=False): return f'<table class="{cls}"{f" style=font-size:{fs}px" if fs else ""}><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr>'+''.join(f'<tr{" class=tot" if tot and i==len(body)-1 else ""}>'+''.join(f'<td{" class=nm" if j==0 else ""}>{c}</td>' for j,c in enumerate(r))+'</tr>' for i,r in enumerate(body))+'</table>'
def pill(t,k): return f'<span class="pill {k}">{t}</span>'
def ch(a,b,inv=False):
    if not b: return '—'
    x=(a/b-1)*100;good=(x>=0)!=inv;c=G if abs(x)<1 else (G if good else RD)
    return f'<span style="color:{c};font-weight:800"><bdi dir="ltr">{"+" if x>0 else ""}{x:.1f}%</bdi></span>'
short=lambda n:(n.split(' - ')[0] if ' - ' in n else n.split(' — ')[-1] if ' — ' in n else n)[:24]
def grouped(cats,a,b,w=1680,h=470,la='أكتوبر',lb='نوفمبر',line=None):
    n=len(cats);mx=max(max(a),max(b),line or 0)*1.15;top=50;bot=h-60;gap=w/n;bw=gap*0.3;Y=lambda v:top+(mx-v)/mx*(bot-top);o=[]
    for k,c in enumerate(cats):
        x=w-(k+0.5)*gap
        for j,(v,col) in enumerate(((a[k],'#C9B8A6'),(b[k],MAR))):
            xx=x+(bw/2+3 if j==0 else -bw/2-3)
            o.append(f'<rect x="{xx-bw/2:.1f}" y="{Y(v):.1f}" width="{bw:.1f}" height="{bot-Y(v):.1f}" rx="4" fill="{col}"/><text x="{xx:.1f}" y="{Y(v)-8:.1f}" text-anchor="middle" font-family="{FONT}" font-size="20" font-weight="800" fill="{INK}">{f(v)}</text>')
        o.append(f'<text direction="rtl" x="{x:.1f}" y="{bot+36}" text-anchor="middle" font-family="{FONT}" font-size="23" font-weight="700" fill="{INK}">{c}</text>')
    if line: y=Y(line);o.append(f'<line x1="0" y1="{y:.1f}" x2="{w}" y2="{y:.1f}" stroke="{RED}" stroke-width="3" stroke-dasharray="12 9"/><text direction="rtl" x="10" y="{y-8:.1f}" text-anchor="start" font-family="{FONT}" font-size="20" font-weight="700" fill="{RED}">نقطة التعادل {f(line)}</text>')
    o.append(f'<line x1="0" y1="{bot}" x2="{w}" y2="{bot}" stroke="{LINE}" stroke-width="2"/>')
    leg=f'<div style="display:flex;gap:30px;font-size:22px;font-weight:700;justify-content:center"><span><span style="display:inline-block;width:22px;height:22px;background:#C9B8A6;border-radius:5px;vertical-align:middle"></span> {la}</span><span><span style="display:inline-block;width:22px;height:22px;background:{MAR};border-radius:5px;vertical-align:middle"></span> {lb}</span></div>'
    return leg+f'<svg direction="ltr" style="direction:ltr" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(o)}</svg>'
# ---------- derived
nd=[d for d in N['days'] if d['total']>0];pmix=lambda X,k:sum(d['p'+k] for d in X['days'])
NC,NK,NA=pmix(N,'cash'),pmix(N,'card'),pmix(N,'apps');OC,OK,OA=pmix(O,'cash'),pmix(O,'card'),pmix(O,'apps')
gap=BE-N['avg'];anom=[d for d in N['days'] if d['anom']]
GM_N=N['NET']-N['cogs_all'];GM_O=O['NET']-O['cogs_all']
A=json.load(open(f'{M}/actual.json'));AR_=A['rows']
NEG=[r for r in AR_ if r['use']<0];POS=[r for r in AR_ if r['use']>0]
TH_NEG=sum(r['th_cost'] for r in NEG);NEGV=-sum(r['val_use'] for r in NEG)
RESALE=738.48  # معمول وبسبوسة وتين ومياه (صافي قبل الضريبة) — فواتير نوفمبر
ACT=A['pos']+TH_NEG+RESALE;BOX=[r for r in AR_ if r['name']=='صندوق ديليفري'][0]
ACT_X=ACT-BOX['val_use']+BOX['th_cost']
PROF_A=N['NET']-ACT-N['fixed'];UNREC=NEGV+TH_NEG
# 1 executive summary
sl('الملخص التنفيذي','شهر نوفمبر 2026 مقارنة بشهر أكتوبر 2026 · المصدر: رواء (المبيعات) ومنصة حباق (التقفيلات والمشتريات والتشغيل)',kp([
 ('مبيعات الشهر',f(N['T']),f"ر.س شاملة الضريبة · أكتوبر {f(O['T'])} ({ch(N['T'],O['T'])})",MAR),
 ('متوسط البيع اليومي',f(N['avg']),f"ر.س · أكتوبر {f(O['avg'])} ({ch(N['avg'],O['avg'])})",MAR),
 ('عدد الفواتير',f(N['INV']),f"أكتوبر {f(O['INV'])} ({ch(N['INV'],O['INV'])})",MAR),
 ('متوسط الفاتورة',f(N['ticket'],2),f"ر.س · أكتوبر {f(O['ticket'],2)} ({ch(N['ticket'],O['ticket'])})",MAR),
 ('أيام فوق نقطة التعادل',f"<bdi dir=ltr>{N['above']} / {N['ndays']}</bdi>",f"التعادل {f(BE)} ر.س يومياً · أكتوبر <bdi dir=ltr>{O['above']} / {O['ndays']}</bdi>",RD),
 ('تكلفة المبيعات الفعلية (جرد)',pc(ACT/N['NET']*100,1),f"{f(ACT)} ر.س · النظرية {pc(N['cogs_all']/N['NET']*100,1)}",RD),
 ('صافي النتيجة (تكلفة فعلية)',f(PROF_A),f"ر.س · بالتكلفة النظرية {f(N['profit'])} · أكتوبر {f(O['profit'])}",RD),
 ('فرق المنصة عن رواء',f(N['plat']-N['T']),f"ر.س على الشهر · {N['match']} يوماً مطابقاً من {N['ndays']}",AM)])+
 f'<div class="verdict" style="font-size:24px;line-height:1.75"><b>الخلاصة:</b> نمت مبيعات نوفمبر بنسبة {(N["T"]/O["T"]-1)*100:.1f}% وارتفع متوسط اليوم إلى {f(N["avg"])} ر.س، لكنه ما زال أقل من نقطة التعادل ({f(BE)}) بنحو {f(gap)} ر.س يومياً (≈ {f(gap*30)} ر.س شهرياً)؛ وبعد جرد 30 نوفمبر ظهرت التكلفة الفعلية للمواد {pc(ACT/N["NET"]*100,1)} مقابل {pc(N["cogs_all"]/N["NET"]*100,1)} نظرياً — الفرق {f(ACT-N["cogs_all"])} ر.س أغلبه <b>صناديق التوصيل ({f(BOX["use"])} صندوق ≈ {f(BOX["val_use"])} ر.س)</b> وهدر وكسر، مع مشتريات غير مسجلة في المنصة. النتيجة بعد التكاليف الثابتة {f(PROF_A)} ر.س.</div>')
# 2 daily sales
sl('المبيعات اليومية — نوفمبر','الأعمدة: مبيعات رواء · النقطة: تقفيلات المنصة · الخط: نقطة التعادل',f'<div class="dchart">{daily([(d["day"],d["total"],d["plat"]) for d in N["days"]],1680,430,BE)}</div>'+
 kp([('أعلى يوم',f(N['best']['total']),f"ر.س · {WD[N['best']['wd']]} {dar(N['best']['day'])}",G),('أقل يوم',f(N['worst']['total']),f"ر.س · {WD[N['worst']['wd']]} {dar(N['worst']['day'])}",RD),
     ('أيام بين 80% و100% من التعادل',str(sum(1 for d in nd if BE*0.8<=d['total']<BE)),'يوماً — الأقرب للتحول للربح',AM),('أيام أقل من 80%',str(sum(1 for d in nd if d['total']<BE*0.8)),f'يوماً (أقل من {f(BE*0.8)} ر.س)',RD)]))
# 3 Oct vs Nov
rows=[('المبيعات (شامل الضريبة)',f(O['T']),f(N['T']),ch(N['T'],O['T'])),('صافي المبيعات (قبل الضريبة)',f(O['NET']),f(N['NET']),ch(N['NET'],O['NET'])),
 ('أيام التشغيل',str(O['ndays']),str(N['ndays']),'—'),('متوسط البيع اليومي',f(O['avg']),f(N['avg']),ch(N['avg'],O['avg'])),
 ('عدد الفواتير',f(O['INV']),f(N['INV']),ch(N['INV'],O['INV'])),('متوسط الفواتير يومياً',f(O['INV']/O['ndays'],1),f(N['INV']/N['ndays'],1),ch(N['INV']/N['ndays'],O['INV']/O['ndays'])),
 ('متوسط الفاتورة',f(O['ticket'],2),f(N['ticket'],2),ch(N['ticket'],O['ticket'])),('الكميات المباعة',f(O['qty']),f(N['qty']),ch(N['qty'],O['qty'])),
 ('المرتجعات (كمية)',f(O['ret']),f(N['ret']),ch(N['ret'],O['ret'],True)),('أيام فوق التعادل',str(O['above']),str(N['above']),'—'),
 ('أعلى يوم',f"{f(O['best']['total'])} ({dar(O['best']['day'])})",f"{f(N['best']['total'])} ({dar(N['best']['day'])})",'—'),
 ('تكلفة الأصناف % (وصفات)',pc(O['ratio']*100,1),pc(N['ratio']*100,1),'—'),('صافي النتيجة التقديرية',f(O['profit']),f(N['profit']),f'<b style="color:{G}">تحسن {f(N["profit"]-O["profit"])}</b>')]
wk=lambda X:[w['total']/w['n'] for w in X['weeks']]
sl('المقارنة مع أكتوبر','المؤشرات الرئيسية · ومتوسط البيع اليومي لكل أسبوع',f'<div class="row" style="gap:34px"><div class="col" style="flex:1.05">{tbl(["المؤشر","أكتوبر","نوفمبر","التغير"],rows,"t sm",19)}</div><div class="col" style="flex:.95"><div class="h3" style="font-size:25px">متوسط البيع اليومي حسب الأسبوع</div><div class="dchart">{grouped(["الأسبوع 1","الأسبوع 2","الأسبوع 3","الأسبوع 4","الأيام الأخيرة"],wk(O),wk(N),780,430,line=BE)}</div><div class="card" style="font-size:20px;line-height:1.7">الأسبوع الثاني من نوفمبر كان الأقوى ({f(N["weeks"][1]["total"]/7)} ر.س يومياً) ثم تراجع الأسبوع الرابع إلى {f(N["weeks"][3]["total"]/7)} ر.س — يحتاج تنشيطاً في النصف الثاني من الشهر (بعد صرف الرواتب تتراجع الحركة).</div></div></div>')
# 4 weekdays
order=[5,6,0,1,2,3,4];wn=[N['wd'].get(str(k),0) for k in order];wo=[O['wd'].get(str(k),0) for k in order]
best=max(order,key=lambda k:N['wd'].get(str(k),0));worst=min(order,key=lambda k:N['wd'].get(str(k),0))
sl('المبيعات حسب أيام الأسبوع','متوسط البيع لكل يوم من أيام الأسبوع · أكتوبر مقابل نوفمبر',f'<div class="dchart">{grouped([WD[k] for k in order],wo,wn,1680,500,line=BE)}</div>'+
 f'<div class="row" style="gap:24px;flex:0"><div class="card" style="flex:1;font-size:22px;line-height:1.7"><b style="color:{G}">الأقوى:</b> {WD[best]} بمتوسط {f(N["wd"][str(best)])} ر.س — اليوم الوحيد الذي يتجاوز التعادل في المتوسط.</div><div class="card" style="flex:1;font-size:22px;line-height:1.7"><b style="color:{RD}">الأضعف:</b> {WD[worst]} بمتوسط {f(N["wd"][str(worst)])} ر.س — مناسب لعرض يومي ثابت (مثل «براد + فطيرة» بسعر خاص).</div><div class="card" style="flex:1;font-size:22px;line-height:1.7"><b style="color:{MAR}">الأربعاء</b> تحسن بقوة ({ch(N["wd"]["2"],O["wd"]["2"])}) والثلاثاء تراجع ({ch(N["wd"]["1"],O["wd"]["1"])}).</div></div>')
# 5 payment mix
cols=[MAR,'#B5523B',AM];partsN=[('شبكة',NK,cols[0]),('نقد',NC,cols[1]),('تطبيقات التوصيل',NA,cols[2])]
sl('طرق الدفع','من تقفيلات المنصة · نوفمبر مقابل أكتوبر',f'<div class="row" style="gap:40px;align-items:center"><div style="flex:0 0 400px">{donut(partsN,390,0.58,(f(NC+NK+NA),"ر.س"))}</div><div class="col" style="flex:1">'+
 tbl(['طريقة الدفع','أكتوبر','الحصة','نوفمبر','الحصة','التغير'],[(a,f(b),pc(b/(OC+OK+OA)*100,1),f(c),pc(c/(NC+NK+NA)*100,1),ch(c,b)) for a,b,c in (('شبكة',OK,NK),('نقد',OC,NC),('تطبيقات التوصيل',OA,NA))]+[('الإجمالي',f(OC+OK+OA),'100%',f(NC+NK+NA),'100%',ch(NC+NK+NA,OC+OK+OA))],'t',22,True)+
 f'<div class="card" style="font-size:21px;line-height:1.7">الشبكة {NK/(NC+NK+NA)*100:.0f}% من المبيعات والنقد يتراجع ({ch(NC,OC)}). تطبيقات التوصيل ما زالت هامشية ({f(NA)} ر.س) رغم تسجيلها في رواء — فرصة نمو إذا فُعّل التسويق عليها.</div>'+
 f'<div class="card" style="font-size:19px;line-height:1.7;border-color:{AM}"><b style="color:{AM}">ملاحظة رواء:</b> تقرير «طرق الدفع» في رواء غير متوازن في {len(anom)} يوماً من نوفمبر (نقد بالسالب في بعض الأيام) والأرجح أنه يخصم مدفوعات المشتريات والمصروفات النقدية من درج الكاش؛ لذلك اعتمدنا توزيع الدفع من التقفيلات وإجمالي المبيعات من تقرير مبيعات رواء.</div></div></div>')
# 6 platform vs rewaa
st=lambda df:pill('مطابق','ok') if abs(df)<=10 else (pill('فرق بسيط','warn') if abs(df)<=150 else pill('فرق','bad'))
rw=[(d['day'][8:],d['pn'],f(d['plat'],2),f(d['total'],2),bd(d['diff'],2),st(d['diff'])) for d in N['days']]
h=15;big=[d for d in N['days'] if abs(d['diff'])>10]
sl('مطابقة تقفيلات المنصة مع رواء','نوفمبر 2026 · ر.س · الفرق = المنصة − رواء',f'<div class="row" style="gap:22px"><div class="col" style="flex:1">{tbl(["اليوم","ت","المنصة","رواء","الفرق","الحالة"],rw[:h],"t sm xs",15)}</div><div class="col" style="flex:1">{tbl(["اليوم","ت","المنصة","رواء","الفرق","الحالة"],rw[h:],"t sm xs",15)}</div><div class="col" style="flex:.75">'+
 kp([('تقفيلات المنصة',f(N['plat']),f'ر.س · {N["pn"]} تقفيلاً',MAR),('مبيعات رواء',f(N['T']),'ر.س',MAR),('صافي الفرق',f(N['plat']-N['T'],2),f'ر.س · أكتوبر {f(O["plat"]-O["T"],2)}',G),('أيام مطابقة',f"{N['match']}",f'يوماً من {N["ndays"]} · أكتوبر {O["match"]} من {O["ndays"]}',G)],2)+
 f'<div class="card" style="font-size:18px;line-height:1.6">تحسنت المطابقة من {O["match"]} إلى {N["match"]} يوماً. الفروق المتبقية صغيرة ومعظمها في <b>الشبكة</b> (المنصة أعلى) في آخر 10 أيام — يجب مطابقة إيصال إغلاق جهاز الشبكة مع التقفيلة يومياً.</div></div></div>')
# 7 items
IO={x['name']:x for x in O['items']};tot=sum(x['sales'] for x in N['items'])
ir=[]
for x in N['items'][:15]:
    o=IO.get(x['name']);ir.append((short(x['name']),f(x['qty']),f(o['qty']) if o else '—',ch(x['qty'],o['qty']) if o else pill('جديد','ok'),f(x['sales']),pc(x['sales']/tot*100,1)))
newi=[x for x in N['items'] if x['name'] not in IO and x['sales']>0];gone=[x for x in O['items'] if x['name'] not in {y['name'] for y in N['items']} and x['sales']>0]
growth=sorted([(x,IO[x['name']]) for x in N['items'] if x['name'] in IO and IO[x['name']]['qty']>=20],key=lambda p:p[0]['qty']/p[1]['qty'])
sl('مبيعات الأصناف','أعلى 15 صنفاً بالمبيعات · الكمية مقارنة بأكتوبر',f'<div class="row" style="gap:30px"><div class="col" style="flex:1.25">{tbl(["الصنف","كمية نوفمبر","كمية أكتوبر","التغير","المبيعات ر.س","الحصة"],ir,"t sm",18)}</div><div class="col" style="flex:.75">'+
 f'<div class="card" style="font-size:20px;line-height:1.75"><b style="color:{G}">الأكثر نمواً:</b> '+'، '.join(f'{short(a["name"])} ({ch(a["qty"],b["qty"])})' for a,b in growth[::-1][:4])+'</div>'+
 f'<div class="card" style="font-size:20px;line-height:1.75"><b style="color:{RD}">الأكثر تراجعاً:</b> '+'، '.join(f'{short(a["name"])} ({ch(a["qty"],b["qty"])})' for a,b in growth[:4])+'</div>'+
 f'<div class="card" style="font-size:20px;line-height:1.75"><b style="color:{MAR}">التركّز:</b> أعلى 6 أصناف = {sum(x["sales"] for x in N["items"][:6])/tot*100:.0f}% من المبيعات؛ الشاي (بخار + تلقيمة + براد) وحده {sum(x["sales"] for x in N["items"] if "شاي" in x["name"])/tot*100:.0f}%.</div>'+
 (f'<div class="card" style="font-size:19px;line-height:1.7"><b style="color:{AM}">أصناف جديدة في نوفمبر:</b> '+'، '.join(f'{short(x["name"])} ({f(x["sales"])} ر.س)' for x in newi[:6])+'</div>' if newi else '')+'</div></div>')
# 8 menu engineering
me=[x for x in N['items'] if x.get('uc') is not None and x['qty']>=5]
avgq=sum(x['qty'] for x in me)/len(me);mg=lambda x:x['net']/x['qty']-x['uc'];avgm=sum(mg(x)*x['qty'] for x in me)/sum(x['qty'] for x in me)
def cls(x):
    hq=x['qty']>=avgq*0.7;hm=mg(x)>=avgm
    return pill('نجم','ok') if hq and hm else (pill('حصان عمل','warn') if hq else (pill('لغز','warn') if hm else pill('ضعيف','bad')))
mr=[(short(x['name']),f(x['qty']),f(x['net']/x['qty'],2),f(x['uc'],2),f(mg(x),2),pc(mg(x)/(x['net']/x['qty'])*100,0),f(mg(x)*x['qty']),cls(x)) for x in sorted(me,key=lambda x:-mg(x)*x['qty'])[:13]]
sl('هندسة المنيو','الهامش لكل صنف = صافي السعر − تكلفة الوصفة · مرتبة حسب إجمالي الربح الإجمالي',f'<div class="row" style="gap:28px"><div class="col" style="flex:1.4">{tbl(["الصنف","الكمية","صافي السعر","التكلفة","الهامش","هامش %","ربح الصنف","التصنيف"],mr,"t sm",17)}</div><div class="col" style="flex:.6">'+
 ''.join(f'<div class="card" style="font-size:19px;line-height:1.65"><b style="color:{c}">{a}</b> {b}</div>' for a,b,c in (('نجم:','مبيعات وهامش عاليان — يُحافظ على الجودة ويُبرز في المنيو.',G),('حصان عمل:','مبيعات عالية وهامش أقل — مراجعة الحصة/السعر بحذر.',AM),('لغز:','هامش عالٍ ومبيعات قليلة — يحتاج ترويجاً وعرضاً أوضح.',AM),('ضعيف:','الاثنان منخفضان — مرشح للتطوير أو الإزالة.',RD)))+
 f'<div class="card" style="font-size:19px;line-height:1.65">إجمالي الربح الإجمالي من الأصناف ذات الوصفة: <b>{f(sum(mg(x)*x["qty"] for x in me))} ر.س</b>. هامش الشاي يتجاوز 90% — رفع متوسط الفاتورة بإضافة صنف ثانٍ مع كل كوب هو أسرع طريق للربح.</div></div></div>')
# 9 COGS & consumption
def qfmt(q,u):
    if u in('جم','g') and q>=1000: return f'{q/1000:,.1f} كجم'
    if u in('مل','ml') and q>=1000: return f'{q/1000:,.1f} لتر'
    return f'{q:,.0f} {u}'
cr=[(c['name'],qfmt(c['qty'],c['unit']),f(c['cost']),pc(c['cost']/N['cogs']*100,0)) for c in N['cons'][:10]]
sl('تكلفة المبيعات واستهلاك المواد','الاستهلاك النظري = مبيعات نوفمبر × وصفات المنصة × أسعار المواد الحالية',f'<div class="row" style="gap:30px"><div class="col" style="flex:1.05">{tbl(["المادة","الكمية المستهلكة","التكلفة ر.س","الحصة"],cr,"t sm",18)}</div><div class="col" style="flex:.95">'+
 kp([('تكلفة الأصناف ذات الوصفة',f(N['cogs']),f"ر.س · {pc(N['ratio']*100,1)} من صافيها",MAR),('التكلفة التقديرية الكلية',f(N['cogs_all'],2),'ر.س بعد تقدير الأصناف بدون وصفة',MAR),('أكتوبر (نفس الطريقة)',f(O['cogs_all'],2),f"ر.س · {pc(O['ratio']*100,1)}",BRN),('مشتريات المواد المسجلة',f(PN['typ'].get('purchase',0)+PN['typ'].get('purchase_order',0)+PN['typ'].get('purchase+expense',0)+PN['typ'].get('purchase_order+expense',0)),'ر.س في نوفمبر (فواتير المنصة)',AM)],2)+
 f'<div class="card" style="font-size:19px;line-height:1.7"><b style="color:{AM}">أصناف بدون وصفة ({f(sum(x["sales"] for x in N["norec"]))} ر.س):</b> '+'، '.join(f'{short(x["name"])} ({f(x["sales"])})' for x in N['norec'] if x['sales']>0)+'. أهمها «المنتجات الشتوية» — يجب إدخال وصفاتها لتظهر تكلفتها الحقيقية.</div>'+
 '<div class="card" style="font-size:17px;line-height:1.55;color:#5b4a40">المشتريات أقل من الاستهلاك لأن جزءاً منه من مخزون أكتوبر؛ الاستهلاك الفعلي من الجرد في الشريحة التالية. تقارب تكلفة الشهرين مصادفة (4,861.82 مقابل 4,861.70).</div></div></div>')
# 9b actual cost from counts
sl('التكلفة الفعلية من الجرد','الاستهلاك الفعلي = جرد 31 أكتوبر + مشتريات نوفمبر المسجلة − جرد 30 نوفمبر · بأسعار المواد الحالية',kp([
 ('مخزون أول الشهر',f(A['open']),'ر.س — جرد 31 أكتوبر',BRN),('مشتريات مواد مسجلة',f(A['pur']),'ر.س — دخلت المخزون في المنصة',BRN),('مخزون آخر الشهر',f(A['close']),'ر.س — جرد 30 نوفمبر',BRN),('الهالك المسجل',f(A['waste'],2),'ر.س — لبنة تالفة 8.25 كجم',RD)])+
 f'<div class="row" style="gap:30px"><div class="col" style="flex:1.1"><div class="card" style="padding:22px 32px">'+
 ''.join(f'<div class="plr{" tot" if t else ""}"><span>{a}</span><span>{b}</span></div>' for a,b,t in (
  ('استهلاك المواد التي نقصت فعلاً (اعتمد من الجرد)',f(A['pos']),0),
  (f'مواد زادت في الجرد بلا فاتورة ({len(NEG)} مادة) — قُدّر استهلاكها من الوصفات',f(TH_NEG),0),
  ('أصناف جاهزة للبيع (معمول، بسبوسة، تين، مياه)',f(RESALE),0),
  ('تكلفة المبيعات الفعلية التقديرية',f'<b>{f(ACT)}</b>',1),
  ('نسبتها من صافي المبيعات',f'<b class="neg">{pc(ACT/N["NET"]*100,1)}</b>',0),
  ('التكلفة النظرية من الوصفات',f(N['cogs_all']),0),('الفرق (فعلي − نظري)',f'<b class="neg">{f(ACT-N["cogs_all"])}</b>',1)))+'</div></div><div class="col" style="flex:.9">'+
 f'<div class="card" style="font-size:20px;line-height:1.7;border-color:{RD}"><b style="color:{RD}">صناديق التوصيل:</b> نقصت {f(BOX["use"])} صندوقاً (من {f(BOX["open"])} إلى {f(BOX["close"])}) بقيمة {f(BOX["val_use"])} ر.س، بينما طلبات التوصيل تحتاج نحو {f(BOX["th_cost"]/2.5)} صندوق فقط. إما أن جرد أكتوبر كان مبالغاً فيه أو أن الصناديق تُستخدم لأغراض أخرى — يلزم التحقق. بدونها تكون التكلفة {pc(ACT_X/N["NET"]*100,1)}.</div>'+
 f'<div class="card" style="font-size:20px;line-height:1.7;border-color:{AM}"><b style="color:{AM}">مشتريات غير مسجلة:</b> {len(NEG)} مادة زادت عن (جرد أكتوبر + المشتريات) بقيمة {f(NEGV)} ر.س، أي أنها اشتُريت دون إدخال فاتورة في المنصة أو أن جرد أكتوبر لم يشملها. قيمة المشتريات غير المسجلة المقدرة ≈ {f(UNREC)} ر.س.</div>'+
 '<div class="card" style="font-size:18px;line-height:1.6;color:#5b4a40">الملاعق الخشبية مستثناة حتى تحديد عدد الحبات في الكرتون، والزعفران موزون مع العلبة. التقدير يفترض أن المواد التي زادت استُهلكت بمعدل الوصفات.</div></div></div>')
VAR=sorted([r for r in POS if r['val_use']-r['th_cost']>40],key=lambda r:-(r['val_use']-r['th_cost']))[:12]
def qf(q,u):
    if u in('جم','مل') and abs(q)>=1000: return f'{q/1000:,.1f} {"كجم" if u=="جم" else "لتر"}'
    return f'{q:,.0f} {u}'
vr=[(r['name'][:30],qf(r['open'],r['unit']),qf(r['close'],r['unit']),qf(r['use'],r['unit']),f(r['val_use']),f(r['th_cost']),f'<b class="neg">{f(r["val_use"]-r["th_cost"])}</b>') for r in VAR]
NG=sorted(NEG,key=lambda r:r['val_use'])[:12]
ng=[(r['name'][:28],qf(r['open'],r['unit']),qf(r['close'],r['unit']),f'<b style="color:{AM}">+{f(-r["val_use"])}</b>') for r in NG]
sl('فروقات المواد: الفعلي مقابل النظري','أكبر المواد التي استُهلك منها أكثر من الوصفات · والمواد التي زادت بلا فاتورة',f'<div class="row" style="gap:28px"><div class="col" style="flex:1.35"><div class="h3" style="font-size:24px">استهلاك أعلى من الوصفات (ر.س)</div>{tbl(["المادة","جرد أكتوبر","جرد نوفمبر","المستهلك","قيمته","النظري","الفرق"],vr,"t sm",16)}</div><div class="col" style="flex:.65"><div class="h3" style="font-size:24px">زادت بلا فاتورة مسجلة</div>{tbl(["المادة","أكتوبر","نوفمبر","الزيادة ر.س"],ng,"t sm",16)}</div></div>')
# 10 purchases
TYP={'expense':'مصروفات','purchase':'فواتير شراء','purchase_order':'فواتير شراء','skip':'لم تُنقل (بقرار)','purchase+expense':'شراء + مصروف','purchase_order+expense':'شراء + مصروف'}
tg=collections.Counter()
for k,v in PN['typ'].items(): tg[TYP.get(k,k)]+=v
sr=[(a,f(b,2),pc(b/PN['total']*100,0)) for a,b in PN['sup'][:6]]
sl('المشتريات والمصروفات','فواتير منصة حباق ونقلها إلى رواء · نوفمبر مقابل أكتوبر',kp([('فواتير نوفمبر',f(PN['total']),f"ر.س · {PN['n']} فاتورة",MAR),('فواتير أكتوبر',f(PO['total']),f"ر.س · {PO['n']} فاتورة (منها تجهيزات وبلاط {f(2550)})",BRN),('المنقول إلى رواء',f"<bdi dir=ltr>{PN['synced']} / {PN['n']}</bdi>",'فاتورة نوفمبر — لا يوجد معلّق',G),('ضريبة المدخلات',f(PN['vat'],2),'ر.س قابلة للاسترداد',MAR)])+
 f'<div class="row" style="gap:30px"><div class="col" style="flex:1"><div class="h3" style="font-size:24px">حسب المورد</div>{tbl(["المورد","المبلغ ر.س","الحصة"],sr,"t sm",18)}</div><div class="col" style="flex:1"><div class="h3" style="font-size:24px">حسب طريقة التسجيل في رواء</div>'+
 tbl(['النوع','المبلغ ر.س','الحصة'],[(a,f(b,2),pc(b/PN['total']*100,0)) for a,b in tg.most_common()],'t sm',19)+
 '<div class="card" style="font-size:19px;line-height:1.7">منذ 26 نوفمبر تُنقل كل فاتورة جديدة تلقائياً كل صباح: المواد الخام كفواتير شراء تدخل المخزون، والباقي مصروفات بتصنيفها (غاز، قرطاسية، ضيافة، صيانة). فاتورة النعناع (195 ر.س) لم تُنقل بقرار الإدارة.</div></div></div>')
# 11 detailed income statement
BED=plat_bed
EMP=[('الرواتب الأساسية','bed-emp-salary'),('بدل السكن','bed-emp-housing'),('التأمينات الاجتماعية','bed-emp-gosi'),('مخصص الإجازات','bed-emp-leave'),('الشهادات الصحية','bed-emp-cert'),('رسوم الإقامات','bed-emp-iqama'),('التأمين الصحي','bed-emp-health'),('رخص العمل','bed-emp-worklic')]
OCC=[('الإيجار','bed-op-rent'),('الكهرباء','bed-op-elec'),('الغاز','bed-op-gas'),('المياه','bed-op-water'),('الإنترنت والاتصالات','bed-op-internet')]
OTH=[('التسويق والإعلان','bed-op-marketing'),('الصيانة','bed-op-maintain'),('النظافة','bed-op-clean'),('نظام نقاط البيع','bed-op-pos'),('رسوم حكومية وبلدية وسجل تجاري','')],[]
v=lambda k:float(BED.get(k) or 0)
GOV=v('bed-op-gov')+v('bed-op-municipal')+v('bed-op-cr')+v('bed-op-civil')
APPS_N=NA/1.15;SHOP_N=N['NET']-APPS_N
NETN=N['NET'];pp=lambda x:pc(x/NETN*100,1)
rows=[];add=lambda a,b,cls='',o='':rows.append((a,b,cls,o))
add('<b>الإيرادات</b>',None,'h')
add('مبيعات المحل (نقد وشبكة) — صافي',SHOP_N);add('مبيعات تطبيقات التوصيل — صافي',APPS_N)
add('صافي المبيعات (بعد ضريبة 15%: '+f(N['T']-NETN)+' ر.س)',NETN,'tot',O['NET'])
add('<b>تكلفة المبيعات</b>',None,'h')
add('مواد مستهلكة فعلياً من الجرد',A['pos']-A['waste'])
add('هالك مسجل (لبنة تالفة)',A['waste'])
add('مواد زادت بلا فاتورة — تقدير بالوصفات',TH_NEG)
add('أصناف جاهزة للبيع (معمول، بسبوسة، تين، مياه)',RESALE)
add('إجمالي تكلفة المبيعات',ACT,'tot',O['cogs_all'])
add('مجمل الربح',NETN-ACT,'big',O['NET']-O['cogs_all'])
EMPT=sum(v(k) for _,k in EMP);OCCT=sum(v(k) for _,k in OCC)
add('<b>الإشغال والمرافق</b>',None,'h')
for n,k in OCC: add(n,v(k))
add('إجمالي الإشغال والمرافق',OCCT,'tot',OCCT)
add('<b>تكاليف الموظفين</b>',None,'h')
for n,k in EMP: add(n,v(k))
add('إجمالي تكاليف الموظفين',EMPT,'tot',EMPT)
add('<b>مصروفات تشغيلية وإدارية</b>',None,'h')
for n,k in OTH[0]: add(n,v(k) if k else GOV)
add('مصروفات تشغيلية أخرى',v('bed-op-other'))
OPX=sum(v(k) for _,k in OTH[0] if k)+GOV+v('bed-op-other')
add('إجمالي المصروفات التشغيلية والإدارية',OPX,'tot',OPX)
TOTF=EMPT+OCCT+OPX
add('إجمالي المصروفات التشغيلية',TOTF,'tot',TOTF)
NETR=NETN-ACT-TOTF
add('صافي الربح (الخسارة) التشغيلي',NETR,'fin',O['profit'])
def fr(x): return '' if x is None else (f'<span class="neg">({f(abs(x))})</span>' if x<0 else f(x))
def render(rs):
    html=''
    for a,b,cls,o in rs:
        if cls=='h': html+=f'<tr><td colspan="4" style="background:{SAND};color:{MAR};font-weight:900;padding:4px 12px;font-size:18px">{a}</td></tr>';continue
        sty='font-weight:900;background:#F7EFE6' if cls in('tot','big') else ''
        if cls=='fin': sty='font-weight:900;background:'+MAR+';color:#fff'
        neg=(not a.startswith('مبيعات')) and cls not in('big','fin') and not a.startswith('صافي المبيعات')
        vv=fr(-b) if neg else fr(b);ov='' if o=='' else (fr(-o) if neg else fr(o))
        if cls=='fin': vv=f'({f(abs(b))})' if b<0 else f(b);ov=f'({f(abs(o))})' if o<0 else f(o)
        sty+=";padding:4px 12px";html+=f'<tr><td style="{sty}">{a}</td><td style="{sty};text-align:left">{vv}</td><td style="{sty};text-align:left">{pp(b) if b else ""}</td><td style="{sty};text-align:left;color:{"#fff" if cls=="fin" else BRN}">{ov}</td></tr>'
    return f'<table class="t" style="font-size:18px;line-height:1.2"><tr><th>البند</th><th style="text-align:left">نوفمبر</th><th style="text-align:left">% الصافي</th><th style="text-align:left">أكتوبر*</th></tr>{html}</table>'
cut=[i for i,r in enumerate(rows) if r[0]=='إجمالي الإشغال والمرافق'][0]+1
need=BE*30*1.0
sl('قائمة الدخل المفصلة — نوفمبر 2026','ر.س · صافي قبل الضريبة · تكلفة المبيعات من جرد 30 نوفمبر · المصروفات الشهرية من دراسة نقطة التعادل في المنصة',
 f'<div class="row" style="gap:26px;flex:0"><div class="col" style="flex:1">{render(rows[:cut])}'+
 f'<div class="card" style="font-size:15.5px;line-height:1.55;padding:12px 18px">* أكتوبر بتكلفة الوصفات (بدون جرد فعلي مقابل). المصروفات التشغيلية شهرية من دراسة نقطة التعادل لحين اعتماد مسير الرواتب والفواتير الفعلية. التعادل يحتاج {f(need)} ر.س مبيعات شهرياً ({f(BE)} يومياً).</div></div>'+
 f'<div class="col" style="flex:1">{render(rows[cut:])}<div class="verdict" style="font-size:19px;padding:14px 22px;line-height:1.6">مجمل الربح <b>{pc((NETN-ACT)/NETN*100,1)}</b> · تكاليف الموظفين <b>{pc(EMPT/NETN*100,1)}</b> · الإيجار والمرافق <b>{pc(OCCT/NETN*100,1)}</b> · صافي النتيجة <b>{f(NETR)} ر.س ({pc(NETR/NETN*100,1)})</b></div></div></div>')
# 12 cash control
sl('الرقابة على النقدية','إيصالات استلام الإيرادات في المنصة مقابل النقد في التقفيلات',kp([('النقد في تقفيلات نوفمبر',f(ON['cash_tot'],2),f"ر.س · {ON['cash_sh']} وردية فيها نقد",MAR),('إيصالات الاستلام',f(ON['rec_tot'],2),f"ر.س · {ON['rec']} إيصالاً",G),('ورديات بدون إيصال',str(ON['nore']),f"بمبلغ {f(ON['nore_cash'],2)} ر.س · أكتوبر {OO['nore']}",RD),('نسبة التغطية',pc((ON['cash_sh']-ON['nore'])/ON['cash_sh']*100,0),f"من ورديات النقد · أكتوبر {pc((OO['cash_sh']-OO['nore'])/OO['cash_sh']*100,0)}",G)])+
 f'<div class="row" style="gap:28px"><div class="card" style="flex:1;font-size:21px;line-height:1.75"><b style="color:{MAR}">النقد يتراجع:</b> النقد في التقفيلات {f(ON["cash_tot"])} ر.س مقابل {f(OO["cash_tot"])} في أكتوبر ({ch(ON["cash_tot"],OO["cash_tot"])}) — اتجاه إيجابي للرقابة لأن 93% من المبيعات شبكة.</div><div class="card" style="flex:1;font-size:21px;line-height:1.75"><b style="color:{RD}">المطلوب:</b> إيصال استلام لكل وردية فيها نقد في نفس اليوم، خصوصاً ورديات الليل (كل الورديات الناقصة ليلية). المطابقة اليومية تنبّه بها صباح كل يوم.</div><div class="card" style="flex:1;font-size:21px;line-height:1.75"><b style="color:{AM}">تقفيلات الشهر:</b> {ON["closings"]} تقفيلاً لـ 30 يوماً (المتوقع 60: ظهر وليل). صُحّح تاريخ تقفيلات الليل المسجلة بعد منتصف الليل تلقائياً.</div></div>')
# 13 operations
hr=[(e.get('name') or '',e.get('position') or '',e.get('iqamaExpiry') or 'غير مسجل',e.get('healthCardExpiry') or '') for e in J['HR']]
sl('التشغيل والرقابة الميدانية','النماذج التشغيلية والموارد البشرية كما هي مسجلة في المنصة',kp([('نماذج الورديات',str(ON['dr']),f"نموذجاً في {ON['dr_days']} أيام فقط · أكتوبر {OO['dr']} في {OO['dr_days']} يوماً",RD),('نسبة إنجاز البنود',pc(ON['dr_avg'],0),'عند تعبئة النموذج',G),('تقفيلات الشهر',str(ON['closings']),'تقفيلاً لـ 30 يوماً (المتوقع 60)',AM),('موظفون مسجلون',str(len(J['HR'])),'في ملف الموارد البشرية بالمنصة',AM)])+
 f'<div class="row" style="gap:28px">'+
 f'<div class="col" style="flex:1.1"><div class="h3" style="font-size:24px">تنبيهات الموارد البشرية</div>{tbl(["الموظف","الوظيفة","انتهاء الإقامة","انتهاء الشهادة الصحية"],hr,"t sm",18)}<div class="card" style="font-size:18px;line-height:1.6;border-color:{RD}"><b style="color:{RD}">عاجل:</b> التواريخ المسجلة منتهية — يجب تحديث الإقامات والشهادات الصحية في المنصة، وإضافة الموظفين غير المسجلين (أحمد الأحمري، أيوب) لتعمل تنبيهات الانتهاء.</div></div></div>')
# 14 achievements
ach=[('ربط المنصة برواء','نقل الوصفات والمواد الخام بوحدات موحدة، وربط كل مادة بمنتجها في رواء.',G),('نقل الفواتير آلياً','كل فواتير نوفمبر ('+str(PN['synced'])+') منقولة لرواء: فواتير شراء PO-3 إلى PO-12 ومصروفات حتى Exp-27، بدون معلّق.',G),
 ('مطابقة يومية تلقائية','منذ 19 نوفمبر تقرير PDF يومي الساعة 4:34 فجراً: المبيعات، المطابقة، الأصناف، الاستهلاك، النقد، الأسعار.',G),('تصحيح البيانات','حذف تقفيلات مكررة، تصحيح تواريخ تقفيلات الليل، إضافة طلبات التطبيقات الناقصة، توحيد وحدات الجرد ودمج 8 مواد مكررة.',MAR),
 ('التقارير الدورية','تقرير أسبوعي (Word/PDF)، تقرير وضع المنصة ورواء، والتقرير الشامل للفترة، وتحديث دراسة نقطة التعادل.',MAR),('جرد آخر الشهر','ورقة جرد 30 نوفمبر (Excel وPDF ونموذج إلكتروني) بوحدات الوصفات، مع أسطر للإضافات.',MAR)]
sl('أبرز أعمال نوفمبر','ما أنجزته نَسَق في التحول الرقمي والرقابة المالية خلال الشهر',f'<div class="fgrid">'+''.join(f'<div class="fc{" good" if c==G else ""}"><h3>{a}</h3><p>{b}</p></div>' for a,b,c in ach)+'</div>')
# 15 alerts & recommendations
recs=[('رفع المبيعات للتعادل',f'الفجوة {f(gap)} ر.س يومياً: عروض «صنف ثانٍ مع الشاي» لرفع متوسط الفاتورة من {f(N["ticket"],2)} إلى 22+ ر.س، وتنشيط أيام {WD[worst]} والثلاثاء.','crit'),
 ('تطبيقات التوصيل',f'مبيعاتها {f(NA)} ر.س فقط في الشهر — تفعيل الظهور والعروض في هنقرستيشن وكيتا ونينجا.',''),
 ('نماذج الورديات',f'سُجلت في {ON["dr_days"]} أيام فقط من 30 — إلزام نموذج صباحي وليلي يومياً ومتابعته في التقرير اليومي.','crit'),
 ('النقد والشبكة','إيصال استلام لكل وردية نقدية، ومطابقة إيصال إغلاق جهاز الشبكة مع التقفيلة (فروق الشبكة تكررت آخر الشهر).',''),
 ('الأسعار والوصفات','قرار أسعار السكر والقهوة والبيستو والحليب بين المنصة ورواء، وإدخال وصفات المنتجات الشتوية والمعمول.',''),
 ('الجرد والموارد البشرية','التحقق من نقص صناديق التوصيل، وإلزام إدخال كل فاتورة شراء في المنصة (مواد زادت بلا فاتورة)، وتحديث الإقامات والشهادات الصحية فوراً.','crit')]
sl('التنبيهات والتوصيات','أولويات ديسمبر 2026',f'<div class="fgrid">'+''.join(f'<div class="fc {c}"><h3>{a}</h3><p>{b}</p></div>' for a,b,c in recs)+'</div>')
# tail
tail=open('tail.txt').read()
tail=tail.replace("TAG='التقرير الشهري · أكتوبر 2026'","TAG='التقرير المالي والتشغيلي · نوفمبر 2026'")
tail=tail.replace('التقرير الشهري<br>أكتوبر 2026','التقرير المالي والتشغيلي<br>نوفمبر 2026')
tail=tail.replace('المبيعات · مطابقة رواء والمنصة · الأصناف · المشتريات · نقطة التعادل · التنبؤات','المبيعات · المقارنة مع أكتوبر · مطابقة المنصة ورواء · الأصناف والتكلفة · المشتريات · قائمة الدخل · التشغيل')
tail=tail.replace('الفترة: 1 – 31 أكتوبر 2026','الفترة: 1 – 30 نوفمبر 2026').replace('نَسَق لحلول الأعمال والتشغيل · نوفمبر 2026','نَسَق لحلول الأعمال والتشغيل · ديسمبر 2026')
tail=tail.replace("('إعداد',AUTHOR,AUTHOR_T)","('إعداد واعتماد',AUTHOR,AUTHOR_T)")
tail=tail.replace("open('report.html','w')",f"open('{M}/monthly.html','w')")
exec(tail)
OUT=f'{M}/حباق-التقرير-المالي-والتشغيلي-نوفمبر-2026.pdf'
r=subprocess.run(['node','pdf.js',os.path.abspath(f'{M}/monthly.html'),OUT,f'{M}/shots'],capture_output=True,text=True);print(r.stdout[-300:],r.stderr[-300:]);print(OUT)
