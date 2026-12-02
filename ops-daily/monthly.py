# usage: python3 monthly.py  -> ../monthly/m.json  (Nov 2026 vs Oct 2026)
import json,os,sys,datetime as dt,collections
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);os.chdir(H)
import recipes_lib,plat
M=os.path.join(H,'..','monthly')
PL=json.load(open(f'{M}/plat.json'))
ING=plat.coll('cost_ingredients');REC=PL['cost_recipes'];CFG=plat.getdoc('fc_meta/config')
SUP=plat.coll('purchases_suppliers')
RWN=json.load(open('cache/rewaa_2026-11-30.json'));RWO=json.load(open(f'{M}/rw_oct.json'))
FIXED=31235.95;BE=1498
f=lambda v,k:float(v.get(k) or 0)
WD=['الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت','الأحد']
def rday(RW,ds):
    x=RW['days'].get(ds) or {};pm={m['name']:float(m['total'] or 0) for m in ((x.get('pay') or {}).get('paymentMethodsValues') or [])}
    s=x.get('sum') or {};tot=float(s.get('totalSalesTaxInclusive') or 0)
    r=dict(day=ds,total=tot,inv=int(s.get('totalNoOfInvoices') or 0),ret=float(s.get('totalReturnedQuantity') or 0),qty=float(s.get('totalSoldQuantity') or 0),
      cash=pm.get('Cash',0),card=pm.get('Credit Card',0)+pm.get('Rewaa Pay',0),apps=sum(v for k,v in pm.items() if k not in('Cash','Credit Card','Rewaa Pay')))
    r['anom']=abs(r['cash']+r['card']+r['apps']-tot)>1;return r
def pclose(ds):
    o=dict(total=0,cash=0,card=0,apps=0,n=0)
    for v in PL['cashier_reports'].values():
        if v.get('date')!=ds: continue
        o['n']+=1;o['total']+=f(v,'grandTotal');o['cash']+=f(v,'cashSales');o['card']+=f(v,'mada')+f(v,'visa')+f(v,'masterCard')
        o['apps']+=sum(f(v,x) for x in ('keeta','hungerStation','ninja','jahez','chefz','otherApp','myTable','gulf','transfer'))
    return o
def agg(rows):
    o={}
    for r in rows:
        n=r['variantName'].strip()
        if n=='رقم الجهاز - number device': continue
        x=o.setdefault(n,dict(name=n,qty=0.0,sales=0.0,net=0.0))
        x['qty']+=float(r.get('totalQuantity') or 0);x['sales']+=float(r.get('salesInclusive') or 0);x['net']+=float(r.get('netSales') or 0)
    return {k:v for k,v in o.items() if v['qty']>0}
per_item=recipes_lib.build(ING,REC,CFG.get('map',{}))
def ucost(name):
    acc=per_item(name)
    if acc is None: return None,None
    uc=0
    for iid,q in acc.items(): g=ING.get(iid,{});uc+=q*float(g.get('price') or 0)/float(g.get('pack') or 1)
    return uc,acc
def month(RW,y,m):
    d0=dt.date(y,m,1);days=[]
    while d0.month==m:
        ds=d0.isoformat();r=rday(RW,ds);p=pclose(ds);r['plat']=p['total'];r['pn']=p['n'];r['pcash']=p['cash'];r['pcard']=p['card'];r['papps']=p['apps'];r['diff']=round(p['total']-r['total'],2);r['wd']=d0.weekday()
        days.append(r);d0+=dt.timedelta(days=1)
    act=[d for d in days if d['total']>0]
    T=sum(d['total'] for d in days);INV=sum(d['inv'] for d in days)
    wd=collections.defaultdict(list)
    for d in act: wd[d['wd']].append(d['total'])
    IT=agg(RW.get('items_mtd',[]))
    cons=collections.Counter();cogs=0;cov=0;norec=[]
    for x in IT.values():
        uc,acc=ucost(x['name'])
        if uc is None: norec.append(x);continue
        x['uc']=uc;x['cost']=uc*x['qty'];cogs+=x['cost'];cov+=x['net']
        for iid,q in acc.items(): cons[iid]+=q*x['qty']
    cl=[]
    for iid,q in cons.items():
        g=ING.get(iid,{});cl.append(dict(name=g.get('name',iid),qty=q,unit=g.get('unit',''),cost=q*float(g.get('price') or 0)/float(g.get('pack') or 1)))
    cl.sort(key=lambda c:-c['cost'])
    NET=T/1.15;ratio=cogs/cov if cov else 0;cogs_all=cogs+sum(x['net'] for x in norec)*ratio
    weeks=[]
    for k in range(0,len(days),7):
        w=days[k:k+7];weeks.append(dict(f=w[0]['day'],t=w[-1]['day'],total=sum(d['total'] for d in w),inv=sum(d['inv'] for d in w),n=len(w)))
    return dict(days=days,T=T,NET=NET,INV=INV,ndays=len(act),avg=T/max(len(act),1),ticket=T/max(INV,1),above=sum(1 for d in act if d['total']>=BE),
        cash=sum(d['cash'] for d in days),card=sum(d['card'] for d in days),apps=sum(d['apps'] for d in days),ret=sum(d['ret'] for d in days),qty=sum(d['qty'] for d in days),
        plat=sum(d['plat'] for d in days),pn=sum(d['pn'] for d in days),match=sum(1 for d in act if abs(d['diff'])<=10),
        best=max(act,key=lambda d:d['total']),worst=min(act,key=lambda d:d['total']),wd={k:sum(v)/len(v) for k,v in wd.items()},
        items=sorted(IT.values(),key=lambda x:-x['sales']),cogs=cogs,cov=cov,ratio=ratio,cogs_all=cogs_all,norec=sorted(norec,key=lambda x:-x['sales']),cons=cl,weeks=weeks,
        fixed=FIXED,profit=NET-cogs_all-FIXED)
N=month(RWN,2026,11);O=month(RWO,2026,10)
# purchases (platform)
def pur(prefix):
    L=[v for v in PL['purchases_invoices'].values() if str(v.get('date','')).startswith(prefix)]
    sup=collections.Counter();typ=collections.Counter()
    for v in L:
        s=SUP.get(v.get('supplierId'),{}).get('name','') or v.get('supplierName','') or 'غير محدد';sup[s]+=float(v.get('total') or 0);typ[v.get('rewaaType') or ('—')]+=float(v.get('total') or 0)
    return dict(n=len(L),total=sum(float(v.get('total') or 0) for v in L),vat=sum(float(v.get('vat') or 0) for v in L),sup=sup.most_common(),typ=dict(typ),
        synced=sum(1 for v in L if v.get('rewaaRef')),refs=sorted([(v.get('date'),SUP.get(v.get('supplierId'),{}).get('name',''),float(v.get('total') or 0),v.get('rewaaRef') or '—') for v in L]))
PN=pur('2026-11');PO=pur('2026-10')
# ops
def ops(prefix):
    DR=[v for v in PL['daily_reports'].values() if str(v.get('date','')).startswith(prefix)]
    VR=[v for v in PL['visit_reports'].values() if str(v.get('date','')).startswith(prefix)]
    linked={v.get('linkedCashierReport') for v in PL['revenue_receipts'].values()}
    CR=[(k,v) for k,v in PL['cashier_reports'].items() if str(v.get('date','')).startswith(prefix)]
    cashsh=[(k,v) for k,v in CR if f(v,'cashSales')>0];nore=[(k,v) for k,v in cashsh if k not in linked]
    RR=[v for v in PL['revenue_receipts'].values() if str(v.get('date','')).startswith(prefix)]
    comp=[]
    for v in DR:
        it=v.get('items') or [];comp.append(sum(1 for i in it if i.get('checked'))/len(it)*100 if it else 0)
    MV=[v for v in PL['inv_moves'].values() if str(v.get('date','')).startswith(prefix)]
    return dict(dr=len(DR),dr_days=len({v.get('date') for v in DR}),dr_avg=sum(comp)/len(comp) if comp else 0,dr_shift=dict(collections.Counter(v.get('shiftType') for v in DR)),
        vis=len(VR),vis_list=[(v.get('date'),v.get('supervisor') or v.get('by') or '',v.get('status') or '') for v in VR],
        closings=len(CR),cash_sh=len(cashsh),nore=len(nore),nore_cash=sum(f(v,'cashSales') for k,v in nore),cash_tot=sum(f(v,'cashSales') for k,v in CR),rec=len(RR),rec_tot=sum(float(v.get('cashAmount') or 0) for v in RR),
        moves=dict(collections.Counter(v.get('type') for v in MV)))
ON=ops('2026-11');OO=ops('2026-10')
HR=[{k:v.get(k) for k in v if k not in('photo','photos','image')} for v in PL['hr_employees'].values()]
out=dict(N=N,O=O,PN=PN,PO=PO,ON=ON,OO=OO,HR=HR,BE=BE)
json.dump(out,open(f'{M}/m.json','w'),ensure_ascii=False,default=str)
for k,X in (('NOV',N),('OCT',O)):
    print(k,'T',round(X['T']),'inv',X['INV'],'days',X['ndays'],'avg',round(X['avg']),'ticket',round(X['ticket'],2),'above',X['above'],'cash/card/apps',round(X['cash']),round(X['card']),round(X['apps']),'plat',round(X['plat']),'match',X['match'],'cogs',round(X['cogs']),round(X['ratio']*100,1),'cogs_all',round(X['cogs_all']),'profit',round(X['profit']),'ret',X['ret'],'items',len(X['items']))
print('PUR N',PN['n'],round(PN['total']),PN['typ'],PN['sup'][:6]);print('PUR O',PO['n'],round(PO['total']),PO['sup'][:5])
print('OPS N',ON);print('OPS O',OO);print('HR',json.dumps(HR,ensure_ascii=False)[:800])
