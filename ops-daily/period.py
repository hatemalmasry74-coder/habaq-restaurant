# usage: python3 period.py FROM TO PFROM PTO OUT.json  — period report data (current vs previous period)
import json,os,sys,datetime as dt,collections
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);os.chdir(H)
import plat,recipes_lib
F,T,PF,PT,OUT=sys.argv[1:6]
C={c:plat.coll(c) for c in ['cashier_reports','revenue_receipts','purchases_invoices','daily_reports','hr_employees','cost_ingredients','cost_recipes','purchases_suppliers','inv_moves']}
CFG=plat.getdoc('fc_meta/config');BED=plat.getdoc('cost_settings/breakeven_detailed')
def rw_for(day):
    p=os.path.join(H,'cache',f'rewaa_{day}.json');return json.load(open(p))
RWC=rw_for(T);RWP=rw_for(PT[:8]+'30' if PT[5:7]=='11' else PT)
f=lambda v,k:float(v.get(k) or 0)
BE=1498;FIXED=31235.95
def days_of(a,b):
    d=dt.date.fromisoformat(a);e=dt.date.fromisoformat(b)
    while d<=e: yield d.isoformat();d+=dt.timedelta(days=1)
def rday(RW,ds):
    x=RW['days'].get(ds) or {};pm={m['name']:float(m['total'] or 0) for m in ((x.get('pay') or {}).get('paymentMethodsValues') or [])}
    s=x.get('sum') or {}
    return dict(total=float(s.get('totalSalesTaxInclusive') or 0),inv=int(s.get('totalNoOfInvoices') or 0),qty=float(s.get('totalSoldQuantity') or 0),ret=float(s.get('totalReturnedQuantity') or 0),
                rcash=pm.get('Cash',0),rcard=pm.get('Credit Card',0)+pm.get('Rewaa Pay',0))
def pclose(ds):
    o=dict(plat=0,cash=0,card=0,apps=0,n=0)
    for v in C['cashier_reports'].values():
        if v.get('date')!=ds: continue
        o['n']+=1;o['plat']+=f(v,'grandTotal');o['cash']+=f(v,'cashSales');o['card']+=f(v,'mada')+f(v,'visa')+f(v,'masterCard')
        o['apps']+=sum(f(v,x) for x in ('keeta','hungerStation','ninja','jahez','chefz','otherApp','myTable','gulf','transfer'))
    return o
def items(RW,a,b):
    o={}
    for r in RW.get('items_mtd',[]):
        d=r.get('completeDate','')[:10]
        if not (a<=d<=b): continue
        n=r['variantName'].strip()
        if n=='رقم الجهاز - number device': continue
        x=o.setdefault(n,dict(name=n,qty=0.0,sales=0.0,net=0.0));x['qty']+=float(r.get('totalQuantity') or 0);x['sales']+=float(r.get('salesInclusive') or 0);x['net']+=float(r.get('netSales') or 0)
    return {k:v for k,v in o.items() if v['qty']>0}
per_item=recipes_lib.build(C['cost_ingredients'],C['cost_recipes'],CFG.get('map',{}))
ING=C['cost_ingredients']
def cost(IT):
    cons=collections.Counter();cogs=cov=0;norec=[]
    for x in IT.values():
        acc=per_item(x['name'])
        if acc is None: norec.append(x);continue
        uc=sum(q*float(ING.get(i,{}).get('price') or 0)/float(ING.get(i,{}).get('pack') or 1) for i,q in acc.items())
        x['uc']=uc;x['cost']=uc*x['qty'];cogs+=x['cost'];cov+=x['net']
        for i,q in acc.items(): cons[i]+=q*x['qty']
    cl=sorted([dict(name=ING.get(i,{}).get('name',i),qty=q,unit=ING.get(i,{}).get('unit',''),cost=q*float(ING.get(i,{}).get('price') or 0)/float(ING.get(i,{}).get('pack') or 1)) for i,q in cons.items()],key=lambda c:-c['cost'])
    ratio=cogs/cov if cov else 0
    return dict(cogs=cogs,cov=cov,ratio=ratio,cogs_all=cogs+sum(x['net'] for x in norec)*ratio,norec=sorted(norec,key=lambda x:-x['sales']),cons=cl)
def period(RW,a,b):
    D=[]
    for ds in days_of(a,b):
        r=rday(RW,ds);p=pclose(ds);r.update(p);r['day']=ds;r['wd']=dt.date.fromisoformat(ds).weekday();r['diff']=round(p['plat']-r['total'],2);D.append(r)
    IT=items(RW,a,b);c=cost(IT)
    T_=sum(d['total'] for d in D);INV=sum(d['inv'] for d in D);n=sum(1 for d in D if d['total']>0)
    return dict(days=D,T=T_,NET=T_/1.15,INV=INV,n=n,avg=T_/max(n,1),ticket=T_/max(INV,1),above=sum(1 for d in D if d['total']>=BE),
        cash=sum(d['cash'] for d in D),card=sum(d['card'] for d in D),apps=sum(d['apps'] for d in D),plat=sum(d['plat'] for d in D),
        qty=sum(d['qty'] for d in D),ret=sum(d['ret'] for d in D),match=sum(1 for d in D if abs(d['diff'])<=10),closings=sum(d['pn'] if 'pn' in d else d['n'] for d in D),
        items=sorted(IT.values(),key=lambda x:-x['sales']),**c)
CUR=period(RWC,F,T);PRV=period(RWP,PF,PT)
# cash control
linked={v.get('linkedCashierReport') for v in C['revenue_receipts'].values()}
CR=[(k,v) for k,v in C['cashier_reports'].items() if F<=str(v.get('date',''))<=T]
cashsh=[(k,v) for k,v in CR if f(v,'cashSales')>0];nore=[(k,v) for k,v in cashsh if k not in linked]
RR=[v for v in C['revenue_receipts'].values() if F<=str(v.get('date',''))<=T]
def shift(v):
    try: return 'الظهر' if dt.datetime.fromisoformat(str(v['createdAt']).replace('Z','+00:00')).hour>=6 else 'الليل'
    except Exception: return ''
cash=dict(cash_sh=len(cashsh),nore=len(nore),nore_cash=sum(f(v,'cashSales') for k,v in nore),cash_tot=sum(f(v,'cashSales') for k,v in CR),rec=len(RR),rec_tot=sum(float(v.get('cashAmount') or 0) for v in RR),
    list=sorted([(v['date'],shift(v),f(v,'cashSales')) for k,v in nore]))
# purchases (platform) in period
SUP=C['purchases_suppliers']
PUR=[dict(date=v.get('date'),sup=SUP.get(v.get('supplierId'),{}).get('name',''),no=v.get('number'),total=float(v.get('total') or 0),vat=float(v.get('vat') or 0),desc=v.get('desc') or '',ref=v.get('rewaaRef') or '—') for v in C['purchases_invoices'].values() if F<=str(v.get('date',''))<=T]
# ops
DR=[v for v in C['daily_reports'].values() if F<=str(v.get('date',''))<=T]
comp=[sum(1 for i in (v.get('items') or []) if i.get('checked'))/len(v['items'])*100 for v in DR if v.get('items')]
ops=dict(dr=len(DR),dr_days=len({v.get('date') for v in DR}),dr_avg=sum(comp)/len(comp) if comp else 0,closings=len(CR),
   hr=[{k:v.get(k) for k in ('name','position','iqamaExpiry','healthCardExpiry')} for v in C['hr_employees'].values()])
# fixed costs (monthly) from breakeven study
v=lambda k:float(BED.get(k) or 0)
fixed=dict(emp=sum(v(k) for k in BED if k.startswith('bed-emp-')),
  occ=sum(v(k) for k in ('bed-op-rent','bed-op-elec','bed-op-gas','bed-op-water','bed-op-internet')),
  mkt=v('bed-op-marketing'),other=sum(v(k) for k in ('bed-op-maintain','bed-op-clean','bed-op-pos','bed-op-gov','bed-op-municipal','bed-op-cr','bed-op-civil','bed-op-other')))
fixed['total']=sum(fixed.values())
json.dump(dict(F=F,T=T,PF=PF,PT=PT,BE=BE,CUR=CUR,PRV=PRV,cash=cash,pur=sorted(PUR,key=lambda x:x['date']),ops=ops,fixed=fixed,
  pdiff=json.load(open(os.path.join(H,'out',f'data_{T}.json'))).get('pdiff',[])),open(OUT,'w'),ensure_ascii=False,default=str)
for k,X in (('CUR',CUR),('PRV',PRV)):
    print(k,'T',round(X['T']),'inv',X['INV'],'avg',round(X['avg']),'ticket',round(X['ticket'],2),'above',X['above'],'mix',round(X['cash']),round(X['card']),round(X['apps']),'plat',round(X['plat']),'match',X['match'],'cogs%',round(X['ratio']*100,1),'cogs_all',round(X['cogs_all']),'items',len(X['items']))
print('cash',{k:v for k,v in cash.items() if k!='list'},'pur',len(PUR),round(sum(p['total'] for p in PUR),2),'ops',{k:v for k,v in ops.items() if k!='hr'},'fixed',fixed)
