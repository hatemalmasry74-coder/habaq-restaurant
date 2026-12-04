import json,sys,collections,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import plat
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','monthly')
I=plat.coll('cost_ingredients');MV=plat.coll('inv_moves')
O=plat.getdoc('inv_counts/count-2026-10');N=plat.getdoc('inv_counts/count-2026-11')
uc=lambda k:float(I[k].get('price') or 0)/float(I[k].get('pack') or 1) if k in I else 0
op={l['itemId']:l['counted'] for l in O['lines']};cl={l['itemId']:l['counted'] for l in N['lines']}
pur=collections.defaultdict(float);waste=collections.defaultdict(float)
for m in MV.values():
    if not str(m.get('date','')).startswith('2026-11'): continue
    if m.get('type') in('purchase','receive_manual'): pur[m['itemId']]+=float(m['qty'])
    if m.get('type')=='waste': waste[m['itemId']]+=float(m['qty'])
SPOON='e4MeC4fekMZNxN5Osobs'
ids=(set(op)|set(cl)|set(pur))-{SPOON}
J=json.load(open(f'{M}/m.json'));TH={c['name']:c for c in J['N']['cons']}
rows=[]
for k in ids:
    if k not in I: continue
    o=op.get(k,0);p=pur.get(k,0);c=cl.get(k,0);w=waste.get(k,0);u=uc(k)
    use=o+p-c  # includes waste
    t=TH.get(I[k]['name'],{})
    rows.append(dict(id=k,name=I[k]['name'],unit=I[k]['unit'],open=o,pur=p,close=c,waste=w,use=use,uc=u,val_open=o*u,val_pur=p*u,val_close=c*u,val_use=use*u,val_waste=w*u,th_qty=t.get('qty',0),th_cost=t.get('cost',0),incl_open=k in op,incl_close=k in cl))
S=lambda f,c=lambda r:True:sum(r[f] for r in rows if c(r))
res=dict(open=S('val_open'),pur=S('val_pur'),close=S('val_close'),use=S('val_use'),waste=S('val_waste'),
  pos=S('val_use',lambda r:r['use']>0),neg=S('val_use',lambda r:r['use']<0),th=J['N']['cogs'],rows=rows)
json.dump(res,open(f'{M}/actual.json','w'),ensure_ascii=False)
print({k:round(v,2) for k,v in res.items() if k!='rows'})
print('NEG (closing > opening+purchases):')
for r in sorted(rows,key=lambda r:r['val_use'])[:14]: print(f"  {r['name'][:28]:30} open {r['open']:>8.0f} pur {r['pur']:>7.0f} close {r['close']:>8.0f} use {r['use']:>8.0f} val {r['val_use']:>8.1f}")
print('TOP USE:')
for r in sorted(rows,key=lambda r:-r['val_use'])[:16]: print(f"  {r['name'][:28]:30} use {r['use']:>8.0f}{r['unit']} val {r['val_use']:>8.1f} theo {r['th_cost']:>8.1f} waste {r['val_waste']:.0f}")
