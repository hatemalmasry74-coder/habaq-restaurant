# Builds ../wk/spec.json + chart PNGs for the Word report (Nassaq letterhead) from the Dec 1-10 report data.
import json,os,re,subprocess
H=os.path.dirname(os.path.abspath(__file__));os.chdir(H);W=os.path.join(H,'..','wk');os.makedirs(W+'/charts',exist_ok=True)
NS={'__name__':'dec10','__file__':os.path.join(H,'dec10_pdf.py')}
exec(open('dec10_pdf.py').read().split('# tail')[0],NS)
g=lambda k:NS[k]
C,P,J,CA,OP,AC,AP=g('C'),g('P'),g('J'),g('CA'),g('OP'),g('AC'),g('AP')
NET,GP,NETR,NETR_P,FIX10,FIX_M,MKT10,BE,BE_M=[g(k) for k in ('NET','GP','NETR','NETR_P','FIX10','FIX_M','MKT10','BE','BE_M')]
WD=g('WD');DAYS=10
AD=str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩');LRE,PDF='‪','‬'
def n(x,d=0):
    if x<0: return LRE+'(-'+f'{abs(x):,.{d}f}'.translate(AD)+')'+PDF
    return f'{x:,.{d}f}'.translate(AD)
def sg(x,d=0):  # signed value with explicit sign, in parentheses
    s=f'{abs(x):,.{d}f}'.translate(AD);return LRE+'('+('+' if x>0 else '-' if x<0 else '')+s+')'+PDF
def pc(x,d=0,sign=False):
    s=f'{abs(x):.{d}f}'.translate(AD);sgn=('+' if x>0 else '-' if x<0 else '') if sign else ('-' if x<0 else '')
    return LRE+'('+sgn+s+'%)'+PDF
def chg(a,b,inv=False):
    if not b: return '—'
    x=(a/b-1)*100;good=(x>=0)!=inv
    return {'t':pc(x,0,True),'c':'2E7D32' if good else 'C00000','b':True}
ar=lambda s:str(s).translate(AD)
R=lambda s:'[[r:'+s+']]';Gx=lambda s:'[[g:'+s+']]';B=lambda s:'[[b:'+s+']]'
def day(ds): return f"{WD[__import__('datetime').date.fromisoformat(ds).weekday()]} {ar(int(ds[8:]))} {'ديسمبر' if ds[5:7]=='12' else 'نوفمبر'}"
short=g('short')
blocks=[];add=blocks.append
H1=lambda t:add({'type':'h','text':t})
PARA=lambda t,**k:add(dict(type='p',text=t,**k))
BUL=lambda items:add({'type':'bullets','items':items})
def TBL(head,rows,widths,total=False,fs=10): add({'type':'table','head':head,'rows':rows,'widths':widths,'total':total,'fs':fs})
def IMG(name,w_cm): add({'type':'img','file':f'charts/{name}.png','w_cm':w_cm})
BRK=lambda:add({'type':'break'})
# ---------- charts
FONT="'Almarai',Tahoma,sans-serif";NS['FONT']=FONT
def arhtml(h): return re.sub(r'>([^<]+)<',lambda m:'>'+m.group(1).translate(AD)+'<',h)
charts={}
def chart(name,html,w):
    charts[name]=(f'<div class="cardx" style="width:{w}px">{arhtml(html)}</div>')
chart('daily',f'<div style="font:700 26px Almarai;color:#C00000;margin:0 6px 8px">المبيعات اليومية — ١ إلى ١٠ ديسمبر (ر.س)</div>'+NS['vbars']([(WD[d['wd']],d['total']) for d in C['days']],1500,520,['#2E6B3A' if d['total']>=BE else ('#B7791F' if d['total']>=BE*0.8 else '#9B2C2C') for d in C['days']],sub=[str(int(d['day'][8:]))+' ديسمبر' for d in C['days']],line=BE,fs=22,lfs=20),1540)
chart('grouped',f'<div style="font:700 26px Almarai;color:#C00000;margin:0 6px 8px">مقارنة يوم بيوم: ١–١٠ ديسمبر مقابل ١–١٠ نوفمبر</div>'+NS['grouped']([str(i+1) for i in range(DAYS)],[d['total'] for d in P['days']],[d['total'] for d in C['days']],1500,470,line=BE,fs=17),1540)
tc=C['cash']+C['card']+C['apps']
pp=[('شبكة (مدى / فيزا / ماستر)',C['card'],'#C00000'),('نقد',C['cash'],'#E8A33D'),('تطبيقات التوصيل',C['apps'],'#7F7F7F')]
chart('pay',f'<div style="display:flex;gap:40px;align-items:center">{NS["donut"](pp,380,0.58,(NS["f"](tc),"ر.س"))}<div style="flex:1">{NS["mini_leg"](pp,tc,24)}</div></div>',1200)
CC,CN=g('CC'),g('CN');totI=sum(x['sales'] for x in C['items'])
pal=['#C00000','#E8A33D','#8B1A1A','#5E7D4E','#7A5C8A','#8A8178']
gp=[(k,v,pal[i]) for i,(k,v) in enumerate(CC.most_common())]
chart('groups',f'<div style="display:flex;gap:40px;align-items:center">{NS["donut"](gp,380,0.56,(NS["f"](totI),"ر.س"))}<div style="flex:1">{NS["mini_leg"](gp,totI,23)}</div></div>',1200)
meth=[(a,v,c) for (a,v,_),c in zip(g('meth'),['#8A8178','#E8A33D','#C00000','#8B1A1A'])]
chart('cogs',f'<div style="font:700 24px Almarai;color:#C00000;margin:0 6px 8px">أربع طرق لقياس تكلفة المبيعات (ر.س · % من صافي المبيعات)</div>'+NS['vbars']([(a,v) for a,v,_ in meth],1300,380,[c for _,_,c in meth],sub=[NS['pc'](v/NET*100,1) for _,v,_ in meth],fs=24,lfs=21),1340)
EMPT,OCCT,OPX=g('EMPT'),g('OCCT'),g('OPX')
sp=[('تكلفة المواد',AC['tot'],'#E8A33D'),('الموظفون',EMPT,'#C00000'),('الإشغال والمرافق',OCCT,'#8B1A1A'),('تشغيلية وإدارية',OPX,'#8A8178'),('صافي الربح',NETR,'#2E7D32')]
chart('struct',f'<div style="display:flex;gap:40px;align-items:center">{NS["donut"](sp,380,0.56,(NS["f"](NET),"صافي المبيعات"))}<div style="flex:1">{NS["mini_leg"](sp,NET,23)}</div></div>',1200)
page='<html><head><meta charset=utf-8><style>body{margin:0;background:#fff;font-family:Almarai} .cardx{background:#fff;border:2px solid #EBD3D3;border-radius:28px;padding:26px 24px;box-shadow:0 6px 18px rgba(150,0,0,.12);margin:20px;direction:rtl}</style></head><body>'
for k,h in charts.items(): open(f'{W}/charts/{k}.html','w').write(page+h+'</body></html>')
js="""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2,viewport:{width:1700,height:900}});
for(const k of process.argv.slice(2)){await p.goto('file://'+process.cwd()+'/charts/'+k+'.html');await p.waitForTimeout(600);await (await p.$('.cardx')).screenshot({path:'charts/'+k+'.png',omitBackground:true});}
await b.close()})()"""
open(f'{W}/shot.js','w').write(js);subprocess.run(['node','shot.js',*charts],cwd=W,check=True)
# ---------- content
add({'type':'title','lines':[('حباق — التقرير المالي والتشغيلي','t'),('الفترة: ١ ديسمبر – ١٠ ديسمبر ٢٠٢٦ · مقارنة بـ ١ – ١٠ نوفمبر','s'),('نسق لحلول الأعمال والتشغيل · مقارنة منصة حباق مع برنامج رواء','r'),('تاريخ الإصدار: ١١ ديسمبر ٢٠٢٦','d')]})
H1('١- الملخص التنفيذي')
GR=(CC['المخبوزات والمعجنات']/CN['المخبوزات والمعجنات']-1)*100
TBL(['المؤشر','القيمة','ملاحظة'],[
 ['مبيعات الفترة',{'t':n(C['T'],2)+' ر.س','c':'C00000','b':True},[pc((C['T']/P['T']-1)*100,0,True),' عن ١–١٠ نوفمبر ',n(P['T'],2)]],
 ['متوسط البيع اليومي',{'t':n(C['avg'])+' ر.س','c':'C00000','b':True},f"التعادل بدون تسويق {n(BE)} · {R(ar(C['above']))} من {R(ar(DAYS))} أيام فوقه"],
 ['الفواتير',{'t':n(C['INV']),'c':'C00000','b':True},f"متوسط الفاتورة {R(n(C['ticket'],2))} ر.س {pc((C['ticket']/P['ticket']-1)*100,1,True)}"],
 ['تكلفة المبيعات المعتمدة',{'t':n(AC['tot'])+' ر.س','c':'C00000','b':True},f"{pc(AC['tot']/NET*100,1)} من صافي المبيعات {n(NET)}"],
 ['التكاليف الثابتة',{'t':n(FIX10)+' ر.س','c':'C00000','b':True},f"حصة ١٠ أيام من {R(n(FIX_M*31/10-MKT10*31/10))} شهرياً — بدون تسويق"],
 ['الربح التقديري',{'t':n(NETR)+' ر.س','c':'2E7D32','b':True},f"بعد التكلفة والتكاليف الثابتة · نوفمبر {n(NETR_P)}"],
 ['المطابقة مع رواء',{'t':sg(C['plat']-C['T'])+' ر.س','c':'C00000','b':True},f"{R(ar(C['match']))} أيام مطابقة من {ar(DAYS)} · عجز نقدي {R(ar(81))} ر.س يوم ١٠ ديسمبر"],
 ['مشتريات لانتيكو (آجل)',{'t':n(704)+' ر.س','c':'C00000','b':True},'مورد العجين والخبز الجديد · PO-20 وPO-21 في رواء'],
],[26,22,52])
PARA(R('تنبيهات الفترة'),heading=True)
BUL([f"{B('تم تغيير مورد العجين والخبز')} إلى «لانتيكو للمطاعم»، والعجين الحالي {R('أفضل بكثير من السابق بشهادة العملاء والشيف')}، وتزامن ذلك مع نمو مبيعات المخبوزات {pc(GR,0,True)}.",
 f"{R(ar(CA['nore']))} وردية نقدية بدون إيصال استلام بقيمة {R(n(CA['nore_cash']))} ر.س، وعجز نقدي {R(ar(81))} ر.س يوم ١٠ ديسمبر.",
 f"مشتريات الأكواب والشاي والجبن وغيرها غير مسجلة في المنصة منذ ٢٨ نوفمبر.",
 f"مبيعات تطبيقات التوصيل {R('صفر')} في ديسمبر (نوفمبر {n(P['apps'])} ر.س).",
 f"الشهادات الصحية المسجلة منتهية منذ ٣١ يوليو، وإقامتان منتهيتان حسب المنصة.",
 f"نماذج الورديات سُجّلت في {R(ar(OP['dr_days']))} يوم فقط من {R(ar(DAYS))}."])
BRK()
H1('٢- المبيعات اليومية')
IMG('daily',16.5)
rows=[];T=dict(t=0,p=0,inv=0,pl=0)
for d,o in zip(C['days'],P['days']):
    st={'t':'مطابق','c':'2E7D32'} if abs(d['diff'])<=10 else {'t':'فرق '+sg(d['diff']),'c':'C00000','b':True}
    rows.append([day(d['day']),{'t':n(d['total'],2),'c':'C00000'},n(o['total'],2),chg(d['total'],o['total']),n(d['inv']),n(d['total']/max(d['inv'],1),2),n(d['plat'],2),st])
rows.append([{'t':'الإجمالي','c':'C00000','b':True},{'t':n(C['T'],2),'b':True,'c':'C00000'},{'t':n(P['T'],2),'b':True},chg(C['T'],P['T']),{'t':n(C['INV']),'b':True},{'t':n(C['ticket'],2),'b':True},{'t':n(C['plat'],2),'b':True},''])
TBL(['اليوم','رواء','نفس اليوم في نوفمبر','التغير','الفواتير','متوسط الفاتورة','المنصة','المطابقة'],rows,[17,12,12,9,8,10,12,20],True,9)
PARA(f"خط التعادل في الرسم {R(n(BE))} ر.س يومياً = {n(BE_M)} × (التكاليف الثابتة بدون التسويق ÷ معه). أعلى يوم الخميس ٣ ديسمبر {R(n(1845))} ر.س، وأقل يوم الأربعاء ٢ ديسمبر {R(n(1127))} ر.س.",small=True)
BRK()
H1('٣- المقارنة مع أول ١٠ أيام من نوفمبر')
cmp=[('المبيعات (شامل الضريبة)',P['T'],C['T'],2,False),('صافي المبيعات (قبل الضريبة)',P['NET'],C['NET'],2,False),('متوسط البيع اليومي',P['avg'],C['avg'],0,False),('عدد الفواتير',P['INV'],C['INV'],0,False),
 ('متوسط الفاتورة',P['ticket'],C['ticket'],2,False),('الكميات المباعة',P['qty'],C['qty'],0,False),('تطبيقات التوصيل',P['apps'],C['apps'],0,False)]
rows=[[a,n(b,d),{'t':n(c,d),'c':'C00000','b':True},chg(c,b)] for a,b,c,d,_ in cmp]
rows+= [[f'أيام فوق التعادل ({n(BE_M)} / {n(BE)})',ar(P['above']),{'t':ar(C['above']),'c':'C00000','b':True},'—'],
 ['تكلفة المواد المعتمدة',pc(AP['tot']/P['NET']*100,1),{'t':pc(AC['tot']/NET*100,1),'c':'C00000','b':True},'—'],
 ['صافي النتيجة التقديرية',n(NETR_P),{'t':n(NETR),'c':'2E7D32','b':True},{'t':'تحسن '+n(NETR-NETR_P),'c':'2E7D32','b':True}]]
TBL(['المؤشر','١–١٠ نوفمبر','١–١٠ ديسمبر','التغير'],rows,[40,20,20,20])
IMG('grouped',16.5)
PARA(f"تفوّق ديسمبر في {R(ar(sum(1 for a,b in zip(C['days'],P['days']) if a['total']>b['total'])))} أيام من ١٠. النمو جاء من عدد الفواتير {pc((C['INV']/P['INV']-1)*100,1,True)} أكثر من قيمتها {pc((C['ticket']/P['ticket']-1)*100,1,True)} — أي زبائن أكثر، وهذا أثر الشتاء والمنتجات الشتوية والعجين الجديد.")
BRK()
H1('٤- المبيعات حسب طرق الدفع')
IMG('pay',13)
tp=P['cash']+P['card']+P['apps']
rows=[[a,n(b),pc(b/tp*100,1),{'t':n(c),'c':'C00000','b':True},pc(c/tc*100,1),chg(c,b)] for a,b,c in (('شبكة',P['card'],C['card']),('نقد',P['cash'],C['cash']),('تطبيقات التوصيل',P['apps'],C['apps']))]
rows.append([{'t':'الإجمالي','c':'C00000','b':True},{'t':n(tp),'b':True},pc(100),{'t':n(tc),'b':True,'c':'C00000'},pc(100),chg(tc,tp)])
TBL(['طريقة الدفع','١–١٠ نوفمبر','الحصة','١–١٠ ديسمبر','الحصة','التغير'],rows,[24,15,13,15,13,20],True)
rows=[[day(d['day']),n(d['card']),{'t':n(d['cash']),'c':'C00000'},pc(d['cash']/max(d['plat'],1)*100),n(d['plat'])] for d in C['days']]
TBL(['اليوم (من التقفيلات)','شبكة','نقد','نسبة النقد','الإجمالي'],rows,[30,18,16,16,20],False,9.5)
PARA(f"الشبكة {pc(C['card']/tc*100,1)} من المبيعات والنقد {pc(C['cash']/tc*100,1)} فقط. المصدر تقفيلات المنصة لأن تقرير طرق الدفع في رواء غير موثوق للنقد.",small=True)
BRK()
H1('٥- مبيعات الأصناف')
IP={x['name']:x for x in P['items']};rows=[]
for x in C['items'][:16]:
    o=IP.get(x['name']);rows.append([short(x['name']),{'t':n(x['qty']),'c':'C00000','b':True},n(o['qty']) if o else '—',chg(x['qty'],o['qty']) if o else {'t':'جديد','c':'2E7D32','b':True},n(x['sales'],2),{'t':pc(x['sales']/totI*100),'c':'C00000'}])
TBL(['الصنف','الكمية','كمية نوفمبر','التغير','المبيعات (ر.س)','الحصة'],rows,[30,12,13,15,17,13],False,9.5)
PARA(R('المبيعات حسب المجموعة'),heading=True)
IMG('groups',13)
rows=[[k,n(CN.get(k,0)),{'t':n(v),'c':'C00000','b':True},pc(v/totI*100),chg(v,CN.get(k,0)) if CN.get(k) else {'t':'جديد','c':'2E7D32','b':True}] for k,v in CC.most_common()]
TBL(['المجموعة','١–١٠ نوفمبر','١–١٠ ديسمبر','الحصة','التغير'],rows,[34,17,17,14,18])
BRK()
H1('٦- هندسة المنيو')
me,mg,avgq,avgm=g('me'),g('mg'),g('avgq'),g('avgm')
def cl(x):
    hq=x['qty']>=avgq*0.7;hm=mg(x)>=avgm
    return ('نجم','2E7D32') if hq and hm else (('حصان عمل','B7791F') if hq else (('لغز','B7791F') if hm else ('ضعيف','C00000')))
rows=[]
for x in sorted(me,key=lambda x:-mg(x)*x['qty']):
    c=cl(x);rows.append([short(x['name']),{'t':n(x['qty']),'c':'C00000'},n(x['net']/x['qty'],2),{'t':n(x['uc'],2),'c':'C00000'},n(mg(x),2),{'t':pc(mg(x)/(x['net']/x['qty'])*100),'c':'C00000'},n(mg(x)*x['qty']),{'t':c[0],'c':c[1],'b':True}])
TBL(['الصنف','الكمية','السعر الصافي','التكلفة','الهامش','هامش %','ربح الصنف','التصنيف'],rows,[24,9,12,10,10,11,12,12],False,9.5)
PARA(f"{R('نجم:')} مبيعات عالية وهامش عالٍ · {R('حصان عمل:')} مبيعات عالية وهامش أقل · {R('لغز:')} هامش عالٍ ومبيعات قليلة · {R('ضعيف:')} الاثنان منخفضان.",small=True)
PARA(f"تكلفة المسخن تشمل تصحيح الدجاج (٥٠ جم للحبة) لأن وصفته في المنصة فيها ٠.١ جم فقط. إجمالي ربح الأصناف ذات الوصفة {R(n(sum(mg(x)*x['qty'] for x in me)))} ر.س في ١٠ أيام.",small=True)
BRK()
H1('٧- استهلاك المواد وتكلفة المبيعات')
qf=g('qfmt')
rows=[[c['name'],{'t':ar(qf(c['qty'],c['unit'])),'c':'C00000'},n(c['cost'],2),{'t':pc(c['cost']/C['cogs']*100),'c':'C00000'}] for c in C['cons'][:15]]
TBL(['المادة','الكمية المستهلكة','التكلفة (ر.س)','الحصة'],rows,[40,22,20,18],False,9.5)
PARA(f"تكلفة الأصناف ذات الوصفة {R(n(C['cogs'],2))} ر.س {pc(C['ratio']*100,1)} من صافيها — بأسعار لانتيكو الجديدة للعجين ({R(ar('1.087'))} ر.س) والفوكاتشا ({R(ar('1.739'))} ر.س).")
IMG('cogs',15)
TBL(['مكوّن التكلفة المعتمدة','المبلغ (ر.س)'],[['تكلفة الأصناف بالوصفات (مع تقدير الأصناف بلا وصفة)',n(AC['base'])],[f"تصحيح دجاج المسخن: {ar(int(AC['msk']))} حبة × ٥٠ جم × ٢٤ ر.س/كجم",n(AC['chk'])],['مخصص هدر وفروقات جرد',pc(10)+' = '+n(AC['waste'])],[{'t':'التكلفة المعتمدة','c':'C00000','b':True},{'t':n(AC['tot'])+' '+pc(AC['tot']/NET*100,1),'c':'C00000','b':True}]],[70,30],True)
nr=[x for x in C['norec'] if x['sales']>0]
PARA(f"أصناف بدون وصفة بمبيعات {R(n(sum(x['sales'] for x in nr)))} ر.س: "+'، '.join(f"{short(x['name'])} ({R(n(x['qty']))})" for x in nr)+'.',small=True)
PARA(f"لا يُعتمد على تكلفة رواء ({n(427)} ر.س فقط) لأن الأصناف المركبة فيه بلا تكلفة مواد. سيناريو جرد نوفمبر {pc(30.4,1)} حدّ أعلى متحفظ.",small=True)
BRK()
H1('٨- قائمة الدخل التقديرية')
strip=lambda s:re.sub('<[^>]+>','',s)
rows=[]
for a,b,c,o in g('rows'):
    a=ar(strip(a))
    if c=='h': rows.append({'sec':a});continue
    neg=(not a.startswith('مبيعات')) and c not in('big','fin') and not a.startswith('صافي المبيعات')
    val=lambda x:'' if x in (None,'') else n(-x if neg else x)
    bold=c in('tot','big','fin')
    cell=lambda t,col=None:{'t':t,'b':bold,**({'c':col} if col else {})}
    rows.append([cell(a,'C00000' if c=='fin' else None),cell(val(b),'C00000' if bold else None),cell(pc(b/NET*100,1) if b else ''),cell(val(o))])
TBL(['البند','١–١٠ ديسمبر','% من الصافي','١–١٠ نوفمبر'],rows,[46,19,15,20],False,9.5)
PARA(f"مجمل الربح {pc(GP/NET*100,1)} · الموظفون {pc(EMPT/NET*100,1)} · الإشغال {pc(OCCT/NET*100,1)} · {B('صافي النتيجة')} {Gx(n(NETR))} ر.س {pc(NETR/NET*100,1)}. بسيناريو تكلفة جرد نوفمبر {pc(30.4,1)} تصبح النتيجة {R(n(NET-NET*0.304-FIX10))} ر.س — الفترة رابحة حتى بالسيناريو المتحفظ.")
IMG('struct',13)
PARA(f"المصروفات الثابتة من دراسة نقطة التعادل × ١٠/٣١ لحين اعتماد مسير ديسمبر والفواتير الفعلية. التسويق محذوف لشهر ديسمبر (وفر {R(n(MKT10))} ر.س في الفترة، {n(4000)} ر.س في الشهر). نوفمبر بنفس الطريقة مع التسويق.",small=True)
BRK()
H1('٩- المشتريات والمخزون')
TBL(['البند','القيمة','ملاحظة'],[['مشتريات لانتيكو للمطاعم',{'t':n(704)+' ر.س','c':'C00000','b':True},'آجلة · ٣٠ نوفمبر – ١٠ ديسمبر · ١٠ توريدات'],['فواتير رواء',{'t':'PO-20 · PO-21','c':'C00000','b':True},'غير مدفوعة · تستحق ٣١ ديسمبر'],
 ['مخزون أول الفترة',{'t':n(20375.43)+' ر.س','c':'C00000','b':True},'جرد ٣٠ نوفمبر المعتمد'],['استهلاك نظري للفترة',{'t':n(C['cogs'])+' ر.س','c':'C00000','b':True},'من الوصفات (أصناف بوصفة)']],[30,25,45])
LT=[('2026-11-30','B2B-0001','عجين نابولي (مادة خام) × ١٥٠',187.5),('2026-12-02','B2B-0002','عجين نابولي × ٥٠',62.5),('2026-12-03','B2B-0003','عجين نابولي × ٥٠',62.5),('2026-12-04','B2B-0004','عجين نابولي × ٥٠',62.5),('2026-12-05','B2B-0005','عجين نابولي × ٥٠',62.5),('2026-12-06','B2B-0006','عجين نابولي × ٦٠',75),('2026-12-06','B2B-0007','خبز فوكاتشا: ١ باتش = ٩ حبات',18),('2026-12-07','B2B-0008','خبز فوكاتشا: ٢ باتش = ١٨ حبة',36),('2026-12-08','B2B-0009','عجين نابولي × ٥٠',62.5),('2026-12-10','B2B-0010','عجين نابولي × ٦٠',75)]
rows=[[day(d),r,s,{'t':n(v,2),'c':'C00000'}] for d,r,s,v in LT]+[[{'t':'الإجمالي (شامل الضريبة)','c':'C00000','b':True},'','',{'t':n(704,2),'c':'C00000','b':True}]]
PARA(R('توريدات لانتيكو حسب كشف الحساب'),heading=True)
TBL(['التاريخ','المرجع','البيان','المبلغ (ر.س)'],rows,[26,17,37,20],True,9.5)
BUL([f"{B('مورد جديد للعجين والخبز:')} عجين نابولي ({ar(520)} وحدة × ١٠٠ جم بسعر {R(ar('1.25'))} ر.س شامل) وخبز فوكاتشا (٣ باتش × ٩ = {R(ar(27))} حبة بسعر {R(ar('2.00'))} ر.س شامل). {R('العجين الحالي أفضل بكثير من السابق بشهادة العملاء والشيف')}.",
 f"اعتُمدت الأسعار الجديدة في المنصة: العجين {R(ar('1.087'))} ر.س للحبة (كان ١.٠٠) والفوكاتشا {R(ar('1.739'))} ر.س (كانت ٢.٦١).",
 "في رواء: PO-20 للعجين والفوكاتشا، ثم مردود لسطر الفوكاتشا وفاتورة PO-21 بالكمية الصحيحة (٢٧ حبة) — مستحق المورد ٧٠٤ ر.س بدون تغيير.",
 f"{R('مشتريات أخرى غير مسجلة منذ ٢٨ نوفمبر:')} الأكواب ({n(C['cons'][0]['qty'])} كوباً) والشاي والجبن والأوراق — يجب إدخال كل فاتورة في المنصة يوم الشراء.",
 "تصحيح التسجيل في رواء (٨ ديسمبر): المنتجات تسجل منتجات، والمصروف مصروف، والأدوات أدوات — أوامر شراء PO-13 إلى PO-19 وحذف ٧ مصروفات خاطئة."])
BRK()
H1('١٠- الرقابة على النقدية')
TBL(['البند','القيمة','ملاحظة'],[['النقد في التقفيلات',{'t':n(CA['cash_tot'])+' ر.س','c':'C00000','b':True},f"{ar(CA['cash_sh'])} وردية فيها نقد"],['إيصالات الاستلام',{'t':n(CA['rec_tot'])+' ر.س','c':'C00000','b':True},f"{ar(CA['rec'])} إيصال"],
 ['ورديات نقدية بلا إيصال',{'t':ar(CA['nore']),'c':'C00000','b':True},f"بقيمة {n(CA['nore_cash'])} ر.س — {pc(100)} من النقد"],['عجز ١٠ ديسمبر',{'t':n(81)+' ر.س','c':'C00000','b':True},'نقد رواء ١٤٤ مقابل تقفيلة ٦٣']],[30,25,45])
rows=[[day(a),b,{'t':n(c),'c':'C00000'}] for a,b,c in CA['list']]
TBL(['التاريخ','الوردية','النقد (ر.س)'],rows,[45,25,30],False,9.5)
PARA("المطلوب: إيصال استلام في المنصة لكل وردية فيها نقد في نفس اليوم، يربطه المحاسب بالتقفيلة ويظهر في التقرير اليومي.",small=True)
BRK()
H1('١١- التشغيل والموارد البشرية')
TBL(['البند','الحالة'],[['نماذج الورديات',f"{R(ar(OP['dr']))} نموذج في {R(ar(OP['dr_days']))} يوم من {ar(DAYS)} · إنجاز {pc(OP['dr_avg'])}"],['التقفيلات',f"{R(ar(OP['closings']))} تقفيلة — تقفيلتان يومياً بلا نقص"],['التقرير اليومي الآلي',f"{R('١٠ / ١٠')} أيام صدر فيها التقرير ٤:٣٤ فجراً"],['نقد بدون إيصال',f"{R(ar(CA['nore']))} وردية"]],[35,65])
def ex(d):
    if not d: return {'t':'غير مسجل','c':'B7791F','b':True}
    return {'t':'منتهية '+ar(d),'c':'C00000','b':True} if d<'2026-12-11' else ar(d)
TBL(['الموظف','الوظيفة','انتهاء الإقامة','انتهاء الشهادة الصحية'],[[e.get('name') or '',e.get('position') or '—',ex(e.get('iqamaExpiry')),ex(e.get('healthCardExpiry'))] for e in OP['hr']],[30,20,25,25])
PARA(f"{R('عاجل:')} تجديد الشهادات الصحية والإقامات المنتهية أو تحديث تواريخها في المنصة.",small=True)
H1('١٢- أبرز أعمال الفترة')
BUL(["جرد ٣٠ نوفمبر في النظامين: المنصة (١١٠ مادة) ورواء (COU-8) مع قيد هدر اللبنة و٦ مواد جديدة.","تصحيح محاسبي في رواء: المنتجات منتجات، والمصروف مصروف، والأدوات أدوات — ٧ أوامر شراء جديدة.",
 "مورد جديد للعجين والخبز (لانتيكو) بجودة أعلى، وتسجيل توريداته في المنصة ورواء واعتماد أسعاره.","التقرير اليومي الآلي: ١٠ تقارير بلا انقطاع.","التقرير الشهري لنوفمبر بالتكلفة الفعلية من الجرد.","إضافة «حليب زعفران» و«ليموناس» للمنصة وربطها برواء (بانتظار المقادير)."])
H1('١٣- التوصيات')
BUL([f"{R('إدخال فواتير الشراء فوراً:')} الأكواب والشاي والجبن والدجاج منذ ٢٨ نوفمبر — في المنصة يوم الشراء.",
 f"{R('النقد والإيصالات:')} إيصال يومي لكل وردية نقدية ومساءلة فورية عن أي عجز.",
 f"{R('الحفاظ على الربح:')} المتوسط أعلى من التعادل بـ{n(C['avg']-BE)} ر.س يومياً بدون تسويق، ويعود التعادل إلى {n(BE_M)} عند عودة التسويق — عرض «شاي + معجنات» لرفع الفاتورة إلى ٢١+ ر.س.",
 f"{R('تطبيقات التوصيل:')} صفر مبيعات — مراجعة تفعيل الحسابات وأسعارها.",
 f"{R('الوصفات والأسعار:')} تصحيح دجاج المسخن، وإدخال وصفات المنتجات الشتوية والمعمول وحليب الزعفران والليموناس، وقرار أسعار السكر والقهوة والبيستو والحليب.",
 f"{R('الموارد البشرية والنماذج:')} تجديد الوثائق المنتهية، وإلزام نموذج الوردية صباحاً وليلاً."])
H1('الاعتماد')
TBL(['الصفة','الاسم والمنصب','التوقيع'],[['إعداد واعتماد',f"{R('حاتم عطية')} — مدير العمليات المالية والتشغيلية",''],['اعتماد',f"{R('أحمد القحطاني')} — المدير العام",'']],[22,53,25])
add({'type':'sign'})
json.dump({'blocks':blocks},open(f'{W}/spec.json','w'),ensure_ascii=False)
print('blocks',len(blocks),'charts',list(charts))
