# usage: python3 dec10_pdf.py  (needs ../dec10/d.json from period.py) -> ../dec10/حباق-تقرير-1-10-ديسمبر-2026.pdf
import json,os,subprocess,collections
H=os.path.dirname(os.path.abspath(__file__));os.chdir(H)
M=os.path.join(H,'..','dec10');J=json.load(open(f'{M}/d.json'))
exec(open('lib.py').read())
import plat as _p
BED=_p.getdoc('cost_settings/breakeven_detailed')
G='#2E6B3A';AM='#B7791F';RD='#9B2C2C';BE=J['BE'];C,P=J['CUR'],J['PRV'];CA=J['cash'];OP=J['ops']
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
dar=lambda d:f"{int(d[8:])} {'ديسمبر' if d[5:7]=='12' else 'نوفمبر'}"
def kp(items,cols=4): return f'<div class="kgrid" style="grid-template-columns:repeat({cols},1fr)">'+''.join(f'<div class="kpi"><div class="kl">{a}</div><div class="kv" style="color:{c}">{b}</div><div class="ks">{t}</div></div>' for a,b,t,c in items)+'</div>'
def tbl(head,body,cls='t',fs=None,tot=False): return f'<table class="{cls}"{f" style=font-size:{fs}px" if fs else ""}><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr>'+''.join(f'<tr{" class=tot" if tot and i==len(body)-1 else ""}>'+''.join(f'<td{" class=nm" if j==0 else ""}>{c}</td>' for j,c in enumerate(r))+'</tr>' for i,r in enumerate(body))+'</table>'
def pill(t,k): return f'<span class="pill {k}">{t}</span>'
def ch(a,b,inv=False):
    if not b: return '—'
    x=(a/b-1)*100;good=(x>=0)!=inv;c=G if abs(x)<1 else (G if good else RD)
    return f'<span style="color:{c};font-weight:800"><bdi dir="ltr">{"+" if x>0 else ""}{x:.1f}%</bdi></span>'
card=lambda body,fs=20,bc=None:f'<div class="card" style="font-size:{fs}px;line-height:1.7{";border-color:"+bc if bc else ""}">{body}</div>'
short=lambda n:(n.split(' - ')[0] if ' - ' in n else n.split(' — ')[-1] if ' — ' in n else n).strip()[:24]
def grouped(cats,a,b,w=1680,h=470,la='1–10 نوفمبر',lb='1–10 ديسمبر',line=None,fs=20):
    n=len(cats);mx=max(max(a),max(b),line or 0)*1.15;top=50;bot=h-60;gap=w/n;bw=gap*0.3;Y=lambda v:top+(mx-v)/mx*(bot-top);o=[]
    for k,c in enumerate(cats):
        x=w-(k+0.5)*gap
        for j,(v,col) in enumerate(((a[k],'#C9B8A6'),(b[k],MAR))):
            xx=x+(bw/2+3 if j==0 else -bw/2-3)
            o.append(f'<rect x="{xx-bw/2:.1f}" y="{Y(v):.1f}" width="{bw:.1f}" height="{bot-Y(v):.1f}" rx="4" fill="{col}"/><text x="{xx:.1f}" y="{Y(v)-8:.1f}" text-anchor="middle" font-family="{FONT}" font-size="{fs}" font-weight="800" fill="{INK}">{f(v)}</text>')
        o.append(f'<text direction="rtl" x="{x:.1f}" y="{bot+36}" text-anchor="middle" font-family="{FONT}" font-size="23" font-weight="700" fill="{INK}">{c}</text>')
    if line: y=Y(line);o.append(f'<line x1="0" y1="{y:.1f}" x2="{w}" y2="{y:.1f}" stroke="{RED}" stroke-width="3" stroke-dasharray="12 9"/>')
    o.append(f'<line x1="0" y1="{bot}" x2="{w}" y2="{bot}" stroke="{LINE}" stroke-width="2"/>')
    leg=f'<div style="display:flex;gap:30px;font-size:22px;font-weight:700;justify-content:center"><span><span style="display:inline-block;width:22px;height:22px;background:#C9B8A6;border-radius:5px;vertical-align:middle"></span> {la}</span><span><span style="display:inline-block;width:22px;height:22px;background:{MAR};border-radius:5px;vertical-align:middle"></span> {lb}</span></div>'
    return leg+f'<svg direction="ltr" style="direction:ltr" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{"".join(o)}</svg>'
def mini_leg(parts,tot,fs=21,cols=1):
    return f'<div style="display:grid;grid-template-columns:repeat({cols},1fr);gap:9px">'+''.join(f'<div style="display:grid;grid-template-columns:22px 1fr 110px 74px;gap:10px;align-items:center;font-size:{fs}px;background:#fff;border-radius:10px;padding:7px 14px;border:1.5px solid {LINE}"><span style="width:20px;height:20px;border-radius:5px;background:{c}"></span><b>{a}</b><span style="text-align:left">{f(v)}</span><span style="text-align:left;color:{BRN}">{pc(v/tot*100,0)}</span></div>' for a,v,c in parts if v>0)+'</div>'
# ---------- derived figures
DAYS=10;MDAYS=31;FIX_M=J['fixed']['total']*DAYS/MDAYS;MKT10=float(BED.get('bed-op-marketing') or 0)*DAYS/MDAYS
FIX10=FIX_M-MKT10  # لا تسويق في ديسمبر (قرار الإدارة)
best=max(C['days'],key=lambda d:d['total']);worst=min(C['days'],key=lambda d:d['total'])
NOV_ACT=0.304  # نسبة التكلفة الفعلية من جرد نوفمبر
NEWP=1.25/1.15  # سعر عجين نابولي من لانتيكو (صافي) مقابل 1.00 في المنصة
def adj(X,new=False):
    msk=sum(x['qty'] for x in X['items'] if x['name'].startswith('مسخن'))
    dq=sum(c['qty'] for c in X['cons'] if c['name'].startswith('عجينة جاهزة'));fq=sum(c['qty'] for c in X['cons'] if c['name'].startswith('خبز فوكاتشا'))
    chk=msk*50*24/1000;base=X['cogs_all'];dp=0 if new else dq*(1.0-NEWP)+fq*(2.61-2/1.15);w=(base+chk+dp)*0.10
    return dict(base=base,chk=chk,msk=msk,dq=dq,dp=dp,waste=w,tot=base+chk+dp+w)
AC,AP=adj(C,True),adj(P)
LP=[x for x in J['pur'] if 'لانتيكو' in x['sup']];LT=sum(x['total'] for x in LP)
RW_COST=427.0  # تكلفة الأصناف المسجلة في رواء (costPerUnit × الكمية) 1–10 ديسمبر
NET=C['NET'];GP=NET-AC['tot'];NETR=GP-FIX10;NETR_P=P['NET']-AP['tot']-FIX_M  # نفس الطريقة
BE_M=BE;MKT_M=float(BED.get('bed-op-marketing') or 0);BE=round(BE_M*(J['fixed']['total']-MKT_M)/J['fixed']['total'])  # تعادل ديسمبر بدون تسويق
C['above']=sum(1 for d in C['days'] if d['total']>=BE)
gapd=BE-C['avg']
import collections as _c
_g=lambda X:_c.Counter({'المخبوزات والمعجنات':sum(x['sales'] for x in X['items'] if any(k in x['name'] for k in ('مسخن','سباريلا','فيتا','بابكا','فوكاشيا','Focaccia')))})
CC_,CN_=_g(C),_g(P)
# 1 executive summary
sl('الملخص التنفيذي','أول 10 أيام من ديسمبر 2026 مقارنة بنفس الفترة من نوفمبر · المصدر: رواء (المبيعات والأصناف) ومنصة حباق (التقفيلات والتكلفة والتشغيل)',kp([
 ('مبيعات الفترة',f(C['T']),f"ر.س شاملة الضريبة · نوفمبر {f(P['T'])} ({ch(C['T'],P['T'])})",MAR),
 ('متوسط البيع اليومي',f(C['avg']),f"ر.س · نوفمبر {f(P['avg'])} ({ch(C['avg'],P['avg'])})",MAR),
 ('عدد الفواتير',f(C['INV']),f"نوفمبر {f(P['INV'])} ({ch(C['INV'],P['INV'])})",MAR),
 ('متوسط الفاتورة',f(C['ticket'],2),f"ر.س · نوفمبر {f(P['ticket'],2)} ({ch(C['ticket'],P['ticket'])})",MAR),
 ('أيام فوق نقطة التعادل',f"<bdi dir=ltr>{C['above']} / {DAYS}</bdi>",f"التعادل {f(BE)} بدون تسويق (كان {f(BE_M)}) · نوفمبر <bdi dir=ltr>{P['above']} / {DAYS}</bdi>",G),
 ('تكلفة المبيعات المعتمدة',pc(AC['tot']/NET*100,1),f"{f(AC['tot'])} ر.س · وصفات + تصحيح + هدر 10%",AM),
 ('صافي النتيجة التقديرية',f(NETR),f"ر.س بعد {f(FIX10)} تكاليف ثابتة (10/31 · بدون تسويق)",G if NETR>=0 else RD),
 ('فرق المنصة عن رواء',bd(C['plat']-C['T']),f"ر.س · {C['match']} أيام مطابقة من {DAYS}",AM)])+
 f'<div class="verdict" style="font-size:23px;line-height:1.75"><b>الخلاصة:</b> بداية ديسمبر هي الأقوى منذ الافتتاح: المبيعات {f(C["T"])} ر.س بنمو {(C["T"]/P["T"]-1)*100:.0f}% عن أول 10 أيام من نوفمبر، ومتوسط اليوم {f(C["avg"])} ر.س — أعلى من نقطة التعادل بدون تسويق ({f(BE)} ر.س) بـ{f(-gapd)} ر.س يومياً، و{C["above"]} أيام من 10 تجاوزتها (نوفمبر: صفر على تعادل {f(BE_M)}). '
 f'النتيجة التقديرية للفترة <b>{f(NETR)} ر.س</b> بتكلفة مواد {pc(AC["tot"]/NET*100,1)}. <b>تم تغيير مورد العجين والخبز</b> إلى «لانتيكو للمطاعم»، والعجين الحالي أفضل بكثير من السابق بشهادة العملاء والشيف — وتزامن ذلك مع نمو المخبوزات <b>{(CC_["المخبوزات والمعجنات"]/CN_["المخبوزات والمعجنات"]-1)*100:.0f}%</b>. أهم المخاطر: مشتريات الأكواب والشاي والجبن وغيرها غير مسجلة منذ 28 نوفمبر، و{CA["nore"]} وردية نقدية بلا إيصال، وعجز نقدي 81 ر.س يوم 10 ديسمبر.</div>')
# 2 daily sales
sl('المبيعات اليومية',f'الأعمدة: مبيعات رواء · النقطة: تقفيلات المنصة · الخط: التعادل بدون تسويق {f(BE)} (= {f(BE_M)} × التكاليف الثابتة بدون التسويق ÷ معه)',f'<div class="dchart">{daily([(d["day"],d["total"],d["plat"]) for d in C["days"]],1680,450,BE)}</div>'+
 kp([('أعلى يوم',f(best['total']),f"ر.س · {WD[best['wd']]} {dar(best['day'])}",G),('أقل يوم',f(worst['total']),f"ر.س · {WD[worst['wd']]} {dar(worst['day'])}",RD),
     ('أيام بين 80% و100% من التعادل',str(sum(1 for d in C['days'] if BE*0.8<=d['total']<BE)),'يوماً — قريبة جداً من الربح',AM),('أيام أقل من 80%',str(sum(1 for d in C['days'] if d['total']<BE*0.8)),f'يوماً (أقل من {f(BE*0.8)} ر.س)',RD)]))
# 3 comparison
rows=[('المبيعات (شامل الضريبة)',f(P['T']),f(C['T']),ch(C['T'],P['T'])),('صافي المبيعات (قبل الضريبة)',f(P['NET']),f(C['NET']),ch(C['NET'],P['NET'])),
 ('متوسط البيع اليومي',f(P['avg']),f(C['avg']),ch(C['avg'],P['avg'])),('عدد الفواتير',f(P['INV']),f(C['INV']),ch(C['INV'],P['INV'])),
 ('متوسط الفواتير يومياً',f(P['INV']/DAYS,1),f(C['INV']/DAYS,1),ch(C['INV'],P['INV'])),('متوسط الفاتورة',f(P['ticket'],2),f(C['ticket'],2),ch(C['ticket'],P['ticket'])),
 ('الكميات المباعة',f(P['qty']),f(C['qty']),ch(C['qty'],P['qty'])),(f'أيام فوق التعادل ({f(BE_M)} / {f(BE)})',str(P['above']),str(C['above']),'—'),
 ('تطبيقات التوصيل',f(P['apps']),f(C['apps']),ch(C['apps'],P['apps'])),('تكلفة المواد المعتمدة %',pc(AP['tot']/P['NET']*100,1),pc(AC['tot']/NET*100,1),'—'),
 ('صافي النتيجة التقديرية',bd(NETR_P),bd(NETR),f'<b style="color:{G}">تحسن {f(NETR-NETR_P)}</b>')]
sl('المقارنة مع أول 10 أيام من نوفمبر','المؤشرات الرئيسية · والمبيعات يوماً بيوم (اليوم 1 مقابل اليوم 1 …) · الخط المتقطع: التعادل بدون تسويق '+f(BE),f'<div class="row" style="gap:30px"><div class="col" style="flex:1">{tbl(["المؤشر","1–10 نوفمبر","1–10 ديسمبر","التغير"],rows,"t sm",19)}</div>'
 f'<div class="col" style="flex:1.15">{grouped([str(i+1) for i in range(DAYS)],[d["total"] for d in P["days"]],[d["total"] for d in C["days"]],900,560,line=BE,fs=15)}'+
 card(f'تفوّق ديسمبر في <b>{sum(1 for a,b in zip(C["days"],P["days"]) if a["total"]>b["total"])} أيام من 10</b>. النمو جاء من عدد الفواتير ({ch(C["INV"],P["INV"])}) أكثر من قيمتها ({ch(C["ticket"],P["ticket"])}) — أي زبائن أكثر، وهذا أثر الشتاء والمنتجات الشتوية.',19)+'</div></div>')
# 4 payment methods
cols=[MAR,'#B5523B',AM];tc=C['cash']+C['card']+C['apps'];tp=P['cash']+P['card']+P['apps']
partsC=[('شبكة (مدى/فيزا/ماستر)',C['card'],cols[0]),('نقد',C['cash'],cols[1]),('تطبيقات التوصيل',C['apps'],cols[2])]
partsP=[('شبكة',P['card'],cols[0]),('نقد',P['cash'],cols[1]),('تطبيقات',P['apps'],cols[2])]
dr=[(d['day'][8:],f(d['card']),f(d['cash']),pc(d['cash']/max(d['plat'],1)*100,0)) for d in C['days']]
sl('المبيعات حسب طرق الدفع','من تقفيلات المنصة (تقرير طرق الدفع في رواء غير موثوق للنقد) · ديسمبر مقابل نوفمبر',
 f'<div class="row" style="gap:34px;align-items:flex-start"><div class="col" style="flex:0 0 420px;align-items:center"><div class="h3" style="font-size:24px;text-align:center">1–10 ديسمبر</div>{donut(partsC,400,0.58,(f(tc),"ر.س"))}{mini_leg(partsC,tc,19)}</div>'
 f'<div class="col" style="flex:0 0 300px;align-items:center"><div class="h3" style="font-size:22px;text-align:center">1–10 نوفمبر</div>{donut(partsP,280,0.58,(f(tp),"ر.س"))}'+
 tbl(['الطريقة','نوفمبر','ديسمبر','التغير'],[(a,f(b),f(c),ch(c,b)) for a,b,c in (('شبكة',P['card'],C['card']),('نقد',P['cash'],C['cash']),('تطبيقات',P['apps'],C['apps']))],'t sm xs',16)+'</div>'
 f'<div class="col" style="flex:1"><div class="h3" style="font-size:22px">يومياً من التقفيلات</div>{tbl(["اليوم","شبكة","نقد","نقد %"],dr,"t sm xs",16)}'+
 card(f'الشبكة <b>{C["card"]/tc*100:.1f}%</b> والنقد {C["cash"]/tc*100:.1f}% فقط. <b style="color:{RD}">تطبيقات التوصيل صفر</b> في ديسمبر (نوفمبر {f(P["apps"])} ر.س).',17)+'</div></div>')
# 5 matching
st=lambda df:pill('مطابق','ok') if abs(df)<=10 else (pill('فرق بسيط','warn') if abs(df)<=50 else pill('فرق','bad'))
rw=[(d['day'][8:],WD[d['wd']],d['n'],f(d['plat'],2),f(d['total'],2),bd(d['diff'],2),f(d['rcash']),f(d['cash']),st(d['diff'])) for d in C['days']]
sl('مطابقة تقفيلات المنصة مع رواء','1–10 ديسمبر 2026 · ر.س · الفرق = المنصة − رواء · نقد رواء من تقرير طرق الدفع',f'<div class="row" style="gap:26px"><div class="col" style="flex:1.45">{tbl(["اليوم","","ت","المنصة","رواء","الفرق","نقد رواء","نقد التقفيلة","الحالة"],rw,"t sm",17)}</div><div class="col" style="flex:.85">'+
 kp([('تقفيلات المنصة',f(C['plat']),f'ر.س · {OP["closings"]} تقفيلة (ظهر وليل)',MAR),('مبيعات رواء',f(C['T']),'ر.س',MAR),('صافي الفرق',f(C['plat']-C['T'],2),'ر.س على 10 أيام',AM),('أيام مطابقة (±10)',f"{C['match']}",f'من {DAYS} · نوفمبر {P["match"]}',G)],2)+
 card(f'<b style="color:{RD}">10 ديسمبر:</b> رواء سجّل نقداً 144 ر.س والتقفيلة 63 فقط → <b>عجز نقدي 81 ر.س</b> (الشبكة متطابقة تقريباً +5). يجب استيضاحه من كاشير الوردية.',18,RD)+
 card('<b style="color:'+AM+'">1 ديسمبر +40 و3 ديسمبر −25:</b> فروق في الشبكة/النقد بين الورديتين؛ باقي الأيام مطابقة أو بفرق ≤10 ر.س.',17,AM)+'</div></div>')
# 6 items
tot=sum(x['sales'] for x in C['items']);IP={x['name']:x for x in P['items']}
def cat(n):
    if 'شاي' in n: return 'الشاي'
    if any(k in n for k in ('مسخن','سباريلا','فيتا','بابكا','فوكاشيا','Focaccia')): return 'المخبوزات والمعجنات'
    if 'شتوي' in n: return 'المنتجات الشتوية'
    if any(k in n for k in ('قهوة','Coffee','آيس','كركدية','نعناع')): return 'القهوة والمشروبات الأخرى'
    if any(k in n for k in ('معمول','مكسرات','بوكس')): return 'الحلويات والمكسرات'
    return 'أخرى'
CC=collections.Counter();CN=collections.Counter()
for x in C['items']: CC[cat(x['name'])]+=x['sales']
for x in P['items']: CN[cat(x['name'])]+=x['sales']
pal=[MAR,'#B5523B',AM,'#5E7D4E','#7A5C8A','#8A8178']
cparts=[(k,v,pal[i]) for i,(k,v) in enumerate(CC.most_common())]
ir=[]
for x in C['items'][:14]:
    o=IP.get(x['name']);ir.append((short(x['name']),f(x['qty']),f(o['qty']) if o else '—',ch(x['qty'],o['qty']) if o else pill('جديد','ok'),f(x['sales']),pc(x['sales']/tot*100,1)))
sl('مبيعات الأصناف','أعلى 14 صنفاً بالمبيعات (شامل الضريبة) · الكمية مقارنة بأول 10 أيام من نوفمبر · ودائرة المجموعات',f'<div class="row" style="gap:30px"><div class="col" style="flex:1.2">{tbl(["الصنف","كمية ديسمبر","كمية نوفمبر","التغير","المبيعات ر.س","الحصة"],ir,"t sm",17)}</div>'
 f'<div class="col" style="flex:.8;align-items:center">{donut(cparts,270,0.56,(f(tot),"ر.س"))}{mini_leg(cparts,tot,16)}'+
 card(f'الشاي بأنواعه <b>{CC["الشاي"]/tot*100:.0f}%</b> والمخبوزات {CC["المخبوزات والمعجنات"]/tot*100:.0f}%. المنتجات الشتوية الجديدة {f(CC["المنتجات الشتوية"])} ر.س ({CC["المنتجات الشتوية"]/tot*100:.0f}%) — رافعة النمو هذا الشهر.',17)+'</div></div>')
# 7 quantities + groups compare
top=[(short(x['name']),x['qty']) for x in sorted(C['items'],key=lambda x:-x['qty'])[:10]]
gr=[(k,f(CN.get(k,0)),f(v),ch(v,CN.get(k,0)) if CN.get(k) else pill('جديد','ok')) for k,v in CC.most_common()]
grow=sorted([(x,IP[x['name']]) for x in C['items'] if x['name'] in IP and IP[x['name']]['qty']>=8],key=lambda p:p[0]['qty']/p[1]['qty'])
sl('الكميات ونمو المجموعات','أعلى 10 أصناف بالكمية · ومبيعات كل مجموعة مقارنة بنوفمبر',f'<div class="row" style="gap:36px"><div class="col" style="flex:1"><div class="h3" style="font-size:24px">الكمية المباعة (وحدة)</div>{hbars(top,820,43)}</div>'
 f'<div class="col" style="flex:1"><div class="h3" style="font-size:24px">المجموعات (ر.س)</div>{tbl(["المجموعة","1–10 نوفمبر","1–10 ديسمبر","التغير"],gr,"t sm",17)}'+
 card(f'<b style="color:{G}">الأكثر نمواً:</b> '+'، '.join(f'{short(a["name"])} ({ch(a["qty"],b["qty"])})' for a,b in grow[::-1][:4]),18)+
 card(f'<b style="color:{RD}">الأكثر تراجعاً:</b> '+'، '.join(f'{short(a["name"])} ({ch(a["qty"],b["qty"])})' for a,b in grow[:4]),18)+'</div></div>')
# 8 menu engineering
me=[x for x in C['items'] if x.get('uc') is not None and x['qty']>=5]
for x in me:
    if x['name'].startswith('مسخن'): x['uc']+=1.2   # تصحيح الدجاج 50 جم
avgq=sum(x['qty'] for x in me)/len(me);mg=lambda x:x['net']/x['qty']-x['uc'];avgm=sum(mg(x)*x['qty'] for x in me)/sum(x['qty'] for x in me)
def cls(x):
    hq=x['qty']>=avgq*0.7;hm=mg(x)>=avgm
    return pill('نجم','ok') if hq and hm else (pill('حصان عمل','warn') if hq else (pill('لغز','warn') if hm else pill('ضعيف','bad')))
mr=[(short(x['name']),f(x['qty']),f(x['net']/x['qty'],2),f(x['uc'],2),f(mg(x),2),pc(mg(x)/(x['net']/x['qty'])*100,0),f(mg(x)*x['qty']),cls(x)) for x in sorted(me,key=lambda x:-mg(x)*x['qty'])[:13]]
sl('هندسة المنيو','الهامش = صافي السعر − تكلفة الوصفة (المسخن مع تصحيح الدجاج) · مرتبة حسب إجمالي ربح الصنف',f'<div class="row" style="gap:28px"><div class="col" style="flex:1.4">{tbl(["الصنف","الكمية","صافي السعر","التكلفة","الهامش","هامش %","ربح الصنف","التصنيف"],mr,"t sm",17)}</div><div class="col" style="flex:.6">'+
 ''.join(card(f'<b style="color:{c}">{a}</b> {b}',18) for a,b,c in (('نجم:','مبيعات وهامش عاليان — يُحافظ عليه ويُبرز.',G),('حصان عمل:','مبيعات عالية وهامش أقل — مراجعة الحصة أو السعر.',AM),('لغز:','هامش عالٍ ومبيعات قليلة — يحتاج ترويجاً.',AM),('ضعيف:','مبيعات وهامش منخفضان — مرشح للمراجعة.',RD)))+
 card(f'إجمالي ربح الأصناف ذات الوصفة: <b>{f(sum(mg(x)*x["qty"] for x in me))} ر.س</b> في 10 أيام.',18)+'</div></div>')
# 9 COGS
def qfmt(q,u):
    if u in('جم','g') and q>=1000: return f'{q/1000:,.1f} كجم'
    if u in('مل','ml') and q>=1000: return f'{q/1000:,.1f} لتر'
    return f'{q:,.0f} {u}'
cr=[(c['name'],qfmt(c['qty'],c['unit']),f(c['cost']),pc(c['cost']/C['cogs']*100,0)) for c in C['cons'][:11]]
meth=[('تكلفة مسجلة في رواء',RW_COST,'#8A8178'),('وصفات المنصة',AC['base'],BRN),('المعتمدة في التقرير',AC['tot'],MAR),('سيناريو جرد نوفمبر (30.4%)',NET*NOV_ACT,RD)]
sl('تكلفة المبيعات واستهلاك المواد','التكلفة المعتمدة = وصفات المنصة × أسعار المواد (بأسعار لانتيكو الجديدة) + تصحيح دجاج المسخن + مخصص هدر وفروقات 10%',
 f'<div class="row" style="gap:30px"><div class="col" style="flex:1">{tbl(["المادة (استهلاك نظري)","الكمية","التكلفة ر.س","الحصة"],cr,"t sm",17)}</div><div class="col" style="flex:1.05">'
 f'<div class="h3" style="font-size:23px">أربع طرق لقياس التكلفة (ر.س · % من صافي المبيعات {f(NET)})</div>{vbars([(a,v) for a,v,_ in meth],860,285,[c for _,_,c in meth],sub=[pc(v/NET*100,1) for _,v,_ in meth],fs=22,lfs=18)}'+
 '<div class="card" style="padding:6px 26px;font-size:19px">'+''.join(f'<div class="plr{" tot" if t else ""}"><span>{a}</span><span>{b}</span></div>' for a,b,t in (
  ('تكلفة الأصناف بالوصفات (مع تقدير الأصناف بلا وصفة)',f(AC['base']),0),(f'تصحيح دجاج المسخن: {f(AC["msk"])} حبة × 50 جم × 24 ر.س/كجم',f(AC['chk']),0),
  ('مخصص هدر وفروقات جرد 10%',f(AC['waste']),0),('التكلفة المعتمدة',f'<b>{f(AC["tot"])} ({pc(AC["tot"]/NET*100,1)})</b>',1)))+'</div>'+
 card(f'<b style="color:{RD}">تكلفة رواء غير صالحة:</b> {f(RW_COST)} ر.س فقط لأن الأصناف المركبة بلا تكلفة مواد. <b style="color:{AM}">وصفة المسخن</b> فيها دجاج 0.1 جم فقط — يجب تصحيحها.',16,AM)+'</div></div>')
# 10 income statement
v=lambda k:float(BED.get(k) or 0);R=DAYS/MDAYS
EMP=[('الرواتب الأساسية','bed-emp-salary'),('بدل السكن','bed-emp-housing'),('التأمينات الاجتماعية','bed-emp-gosi'),('مخصص الإجازات','bed-emp-leave'),('الشهادات الصحية والإقامات ورخص العمل','')]
EMP_O=v('bed-emp-cert')+v('bed-emp-iqama')+v('bed-emp-health')+v('bed-emp-worklic')
OCC=[('الإيجار','bed-op-rent'),('الكهرباء','bed-op-elec'),('الغاز','bed-op-gas'),('المياه والإنترنت','')]
OCC_O=v('bed-op-water')+v('bed-op-internet')
OTH=[('التسويق والإعلان','bed-op-marketing'),('الصيانة والنظافة',''),('نظام نقاط البيع','bed-op-pos'),('رسوم حكومية وبلدية وسجل تجاري','-gov'),('مصروفات تشغيلية أخرى','bed-op-other')]
MC=v('bed-op-maintain')+v('bed-op-clean');GOV=v('bed-op-gov')+v('bed-op-municipal')+v('bed-op-cr')+v('bed-op-civil')
APPS_N=C['apps']/1.15;APPS_P=P['apps']/1.15
rows=[];add=lambda a,b,cls='',o='':rows.append((a,b,cls,o))
add('<b>الإيرادات</b>',None,'h')
add('مبيعات المحل (نقد وشبكة) — صافي',NET-APPS_N,'',P['NET']-APPS_P);add('مبيعات تطبيقات التوصيل — صافي',APPS_N,'',APPS_P)
add(f'صافي المبيعات (ضريبة 15%: {f(C["T"]-NET)})',NET,'tot',P['NET'])
add('<b>تكلفة المبيعات</b>',None,'h')
add('مواد حسب الوصفات',AC['base'],'',AP['base']);add('تصحيح دجاج المسخن',AC['chk'],'',AP['chk']);add('فرق أسعار المورد السابق (نوفمبر)',0.0,'',AP['dp']);add('مخصص هدر وفروقات 10%',AC['waste'],'',AP['waste'])
add('إجمالي تكلفة المبيعات',AC['tot'],'tot',AP['tot'])
add('مجمل الربح',GP,'big',P['NET']-AP['tot'])
add('<b>الإشغال والمرافق</b>',None,'h')
for n,k in OCC: x=(v(k) if k else OCC_O)*R;add(n,x,'',x)
OCCT=(sum(v(k) for _,k in OCC if k)+OCC_O)*R;add('إجمالي الإشغال والمرافق',OCCT,'tot',OCCT)
cut=len(rows)
add('<b>تكاليف الموظفين</b>',None,'h')
for n,k in EMP: x=(v(k) if k else EMP_O)*R;add(n,x,'',x)
EMPT=(sum(v(k) for _,k in EMP if k)+EMP_O)*R;add('إجمالي تكاليف الموظفين',EMPT,'tot',EMPT)
add('<b>مصروفات تشغيلية وإدارية</b>',None,'h')
for n,k in OTH:
    x=(MC if k=='' else GOV if k=='-gov' else v(k))*R
    if k=='bed-op-marketing': add('التسويق والإعلان (لا تسويق في ديسمبر)',0.0,'',x)
    else: add(n,x,'',x)
OPX=FIX10-OCCT-EMPT;add('إجمالي المصروفات التشغيلية والإدارية',OPX,'tot',OPX+MKT10)
add('إجمالي المصروفات الثابتة',FIX10,'tot',FIX_M)
add('صافي الربح (الخسارة) التقديري',NETR,'fin',NETR_P)
def fr(x): return '' if x is None else (f'<span class="neg">({f(abs(x))})</span>' if x<0 else f(x))
pp=lambda x:pc(x/NET*100,1)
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
    return f'<table class="t" style="font-size:18px;line-height:1.2"><tr><th>البند</th><th style="text-align:left">1–10 ديسمبر</th><th style="text-align:left">% الصافي</th><th style="text-align:left">1–10 نوفمبر</th></tr>{html}</table>'
sp=[('تكلفة المواد',AC['tot'],'#B5523B'),('الموظفون',EMPT,MAR),('الإشغال والمرافق',OCCT,AM),('تشغيلية وإدارية',OPX,'#8A8178')]
sl('قائمة الدخل التقديرية — 1 إلى 10 ديسمبر','ر.س · صافي قبل الضريبة · المصروفات الثابتة من دراسة التعادل × 10/31 · ديسمبر بلا تسويق',
 f'<div class="row" style="gap:26px;flex:0"><div class="col" style="flex:1">{render(rows[:cut])}'
 f'<div class="row" style="gap:16px;align-items:center"><div style="flex:0 0 175px">{donut(sp,175,0.55,(f(NET),"صافي"))}</div><div style="flex:1">{mini_leg(sp,NET,13,2)}</div></div></div>'
 f'<div class="col" style="flex:1">{render(rows[cut:])}<div class="verdict" style="font-size:18.5px;padding:14px 22px;line-height:1.6">مجمل الربح <b>{pc(GP/NET*100,1)}</b> · الموظفون <b>{pc(EMPT/NET*100,1)}</b> · الإشغال <b>{pc(OCCT/NET*100,1)}</b> · صافي النتيجة <b>{f(NETR)} ر.س ({pc(NETR/NET*100,1)})</b>. بسيناريو تكلفة جرد نوفمبر (30.4%) تصبح النتيجة <b>{f(NET-NET*NOV_ACT-FIX10)}</b> ر.س — أي أن الفترة رابحة حتى بالسيناريو المتحفظ.</div>'
 +card(f'المصروفات من دراسة التعادل لحين اعتماد مسير ديسمبر والفواتير الفعلية. التسويق محذوف لديسمبر (وفر {f(MKT10)} ر.س في الفترة، 4,000 ر.س في الشهر).',15)+'</div></div>')
# 11 purchases / inventory
sl('المشتريات والمخزون','منصة حباق ورواء · 1–10 ديسمبر',kp([('مشتريات لانتيكو (آجل)',f(704),'ر.س · 30 نوفمبر–10 ديسمبر · 10 توريدات',G),('فواتير رواء','2','PO-20 + PO-21 · آجلة · تستحق 31 ديسمبر',G),
 ('مخزون أول الفترة',f(20375.43),'ر.س — جرد 30 نوفمبر المعتمد',BRN),('استهلاك نظري للفترة',f(C['cogs']),'ر.س من الوصفات (أصناف بوصفة)',MAR)])+
 f'<div class="row" style="gap:28px"><div class="col" style="flex:1"><div class="h3" style="font-size:24px">أعلى المواد سحباً من المخزون (نظرياً)</div>'+tbl(['المادة','الكمية','القيمة ر.س'],[(c['name'],qfmt(c['qty'],c['unit']),f(c['cost'])) for c in C['cons'][:8]],'t sm',18)+'</div><div class="col" style="flex:1">'+
 card(f'<b style="color:{G}">مورد جديد للعجين والخبز — لانتيكو للمطاعم:</b> عجين نابولي (520 وحدة × 100 جم بسعر 1.25 ر.س شامل) وخبز فوكاتشا (3 باتش × 9 = 27 حبة بسعر 2.00 ر.س شامل)، آجل بقيمة 704 ر.س. <b>العجين الحالي أفضل بكثير من السابق بشهادة العملاء والشيف</b>. اعتُمدت الأسعار الجديدة في المنصة: العجين {NEWP:.3f} ر.س (كان 1.00) والفوكاتشا 1.739 ر.س (كانت 2.61).',17,G)+
 card(f'<b style="color:{RD}">مشتريات أخرى غير مسجلة منذ 28 نوفمبر:</b> الأكواب ({f(C["cons"][0]["qty"])} كوباً) والشاي ({qfmt(C["cons"][3]["qty"],"جم")}) والجبن والأوراق — يجب إدخال كل فاتورة في المنصة يوم الشراء، والنقل لرواء تلقائي كل صباح.',16.5,RD)+
 card('<b style="color:'+G+'">تصحيح التسجيل في رواء (8 ديسمبر):</b> بناءً على قاعدة «المنتجات تسجل منتجات، والمصروف مصروف، والأدوات أدوات» نُقلت مصروفات «Direct Cost» إلى أوامر شراء (PO-13 إلى PO-19) وأُنشئ تصنيف «أدوات ومعدات» وخمسة منتجات وثلاثة موردين، وحُذفت 7 مصروفات خاطئة.',16.5,G)+
 '</div></div>')
# 12 cash control
nl=CA['list']
sl('الرقابة على النقدية','إيصالات استلام الإيرادات في المنصة مقابل النقد في التقفيلات',kp([('النقد في التقفيلات',f(CA['cash_tot']),f"ر.س · {CA['cash_sh']} وردية فيها نقد",MAR),('إيصالات الاستلام',f(CA['rec_tot']),f"ر.س · {CA['rec']} إيصال",RD),('ورديات نقدية بلا إيصال',str(CA['nore']),f"بقيمة {f(CA['nore_cash'])} ر.س — 100% من النقد",RD),('عجز 10 ديسمبر',f(81),'ر.س نقد رواء 144 مقابل تقفيلة 63',RD)])+
 f'<div class="row" style="gap:28px"><div class="col" style="flex:1">{tbl(["التاريخ","الوردية","النقد ر.س"],[(dar(a),b,f(c)) for a,b,c in nl[:7]],"t sm",18)}</div><div class="col" style="flex:1">{tbl(["التاريخ","الوردية","النقد ر.س"],[(dar(a),b,f(c)) for a,b,c in nl[7:]],"t sm",18)}</div><div class="col" style="flex:1.1">'+
 card(f'النقد صغير ({C["cash"]/tc*100:.1f}% من المبيعات) لكن <b>لم يُسلَّم أي إيصال</b> في ديسمبر. المطلوب: إيصال استلام في المنصة لكل وردية فيها نقد، يربطه المحاسب بالتقفيلة، ويظهر في التقرير اليومي.',19,RD)+
 card('العجز النقدي يتكرر حين لا يُسلَّم النقد يومياً — أول عجز ملموس في ديسمبر كان 10 ديسمبر (81 ر.س).',18,AM)+'</div></div>')
# 13 operations & HR
def exp(d):
    if not d: return pill('غير مسجل','warn')
    return pill('منتهية '+d,'bad') if d<'2026-12-11' else d
hr=[(e.get('name') or '',e.get('position') or '—',exp(e.get('iqamaExpiry')),exp(e.get('healthCardExpiry'))) for e in OP['hr']]
sl('التشغيل والموارد البشرية','النماذج التشغيلية والموظفون كما هي مسجلة في المنصة',kp([('نماذج الورديات',str(OP['dr']),f"نموذج في {OP['dr_days']} يوم من 10",RD),('نسبة إنجاز البنود',pc(OP['dr_avg'],0),'في النموذج المسجل',G),('التقفيلات',str(OP['closings']),'تقفيلتان يومياً بلا نقص',G),('التقرير اليومي الآلي','10 / 10','أيام صدر فيها التقرير 4:34 فجراً',G)])+
 f'<div class="row" style="gap:28px"><div class="col" style="flex:1.2"><div class="h3" style="font-size:24px">تنبيهات الإقامات والشهادات الصحية</div>{tbl(["الموظف","الوظيفة","انتهاء الإقامة","انتهاء الشهادة الصحية"],hr,"t sm",18)}</div><div class="col" style="flex:.8">'+
 card('<b style="color:'+RD+'">عاجل:</b> كل الشهادات الصحية المسجلة منتهية منذ 31 يوليو، وإقامتان منتهيتان حسب المنصة. إما تجديدها أو تحديث التواريخ في المنصة — مخالفة البلدية والجوازات أعلى بكثير من التكلفة.',19,RD)+
 card('<b style="color:'+AM+'">نماذج الورديات:</b> نموذج واحد فقط في 10 أيام. النموذج اليومي (فتح/إغلاق، نظافة، حرارة الثلاجات، الهدر) هو دليل الرقابة الوحيد على التشغيل.',19,AM)+'</div></div>')
# 14 achievements
ach=[('جرد 30 نوفمبر في النظامين','إدخال الجرد في المنصة (110 مادة) وفي رواء (COU-8)، مع قيد هدر اللبنة و6 مواد جديدة.',G),('تصحيح محاسبي في رواء','إعادة تصنيف المصروفات: منتجات البيع كمنتجات، والمصروف مصروف، والأدوات أدوات — 7 أوامر شراء جديدة وصور توثيق.',G),
 ('التقرير اليومي الآلي','10 تقارير يومية بلا انقطاع: المطابقة، الأصناف، الاستهلاك، النقد، فروق الأسعار.',G),('التقرير الشهري لنوفمبر','تقرير مالي وتشغيلي شامل بالتكلفة الفعلية من الجرد وقائمة دخل مفصلة.',MAR),
 ('أصناف ووصفات جديدة','إضافة «حليب زعفران» و«ليموناس» للمنصة وربطها برواء (بانتظار مقادير الوصفة).',MAR),('مورد جديد للعجين والخبز','الانتقال إلى «لانتيكو للمطاعم» بعجين نابولي أفضل بكثير بشهادة العملاء والشيف، وتسجيل توريداته في المنصة ورواء (PO-20 وPO-21 آجل) واعتماد أسعاره الجديدة.',G)]
sl('أبرز أعمال الفترة','ما أنجزته نَسَق في الرقابة المالية والتحول الرقمي خلال 1–10 ديسمبر',f'<div class="fgrid">'+''.join(f'<div class="fc{" good" if c==G else ""}"><h3>{a}</h3><p>{b}</p></div>' for a,b,c in ach)+'</div>')
# 15 recommendations
recs=[('إدخال فواتير الشراء فوراً','سُجّلت توريدات لانتيكو؛ وبقيت الأكواب والشاي والجبن والدجاج وغيرها منذ 28 نوفمبر — إدخالها في المنصة يوم الشراء.','crit'),
 ('النقد والإيصالات',f'{CA["nore"]} وردية نقدية بلا إيصال، وعجز 81 ر.س يوم 10 ديسمبر: إيصال يومي لكل وردية ومساءلة فورية عن أي عجز.','crit'),
 ('الحفاظ على الربح',f'المتوسط أعلى من التعادل بـ{f(-gapd)} ر.س يومياً بدون تسويق، وعند عودة التسويق يرتفع التعادل إلى {f(BE_M)}: عرض «شاي + معجنات» لرفع الفاتورة من {f(C["ticket"],2)} إلى 21+ ر.س، والتركيز على أيام الثلاثاء والسبت.',''),
 ('تطبيقات التوصيل','صفر مبيعات في ديسمبر — مراجعة تفعيل الحسابات في هنقرستيشن وكيتا ونينجا وأسعارها.',''),
 ('الوصفات والأسعار','تصحيح كمية دجاج المسخن، وإدخال وصفات المنتجات الشتوية والمعمول وحليب الزعفران والليموناس، وقرار أسعار السكر والقهوة والبيستو والحليب.',''),
 ('الموارد البشرية والنماذج','تجديد الشهادات الصحية والإقامات المنتهية أو تحديثها، وإلزام نموذج الوردية مرتين يومياً.','crit')]
sl('التنبيهات والتوصيات','أولويات بقية ديسمبر 2026',f'<div class="fgrid">'+''.join(f'<div class="fc {c}"><h3>{a}</h3><p>{b}</p></div>' for a,b,c in recs)+'</div>')
# tail
import re
S[:]=[(t,k,re.sub(r'و(\d)',r'و&#8207;\1',b)) for t,k,b in S]
tail=open('tail.txt').read()
tail=tail.replace("TAG='التقرير الشهري · أكتوبر 2026'","TAG='التقرير المالي والتشغيلي · 1–10 ديسمبر 2026'")
tail=tail.replace('التقرير الشهري<br>أكتوبر 2026','التقرير المالي والتشغيلي<br>1 – 10 ديسمبر 2026')
tail=tail.replace('المبيعات · مطابقة رواء والمنصة · الأصناف · المشتريات · نقطة التعادل · التنبؤات','المبيعات · طرق الدفع · الأصناف · التكلفة · قائمة الدخل · النقد · التشغيل')
tail=tail.replace('الفترة: 1 – 31 أكتوبر 2026','الفترة: 1 – 10 ديسمبر 2026 · مقارنة بـ 1 – 10 نوفمبر').replace('نَسَق لحلول الأعمال والتشغيل · نوفمبر 2026','نَسَق لحلول الأعمال والتشغيل · ديسمبر 2026')
tail=tail.replace("('إعداد',AUTHOR,AUTHOR_T)","('إعداد واعتماد',AUTHOR,AUTHOR_T)")
tail=tail.replace("open('report.html','w')",f"open('{M}/dec10.html','w')")
exec(tail)
OUT=f'{M}/حباق-التقرير-المالي-والتشغيلي-1-10-ديسمبر-2026.pdf'
r=subprocess.run(['node','pdf.js',os.path.abspath(f'{M}/dec10.html'),OUT,f'{M}/shots'],capture_output=True,text=True);print(r.stdout[-600:],r.stderr[-300:]);print(OUT)
print('NET',round(NET),'COGS',AC,'FIX10',round(FIX10),'NETR',round(NETR),'NETR_P',round(NETR_P))
