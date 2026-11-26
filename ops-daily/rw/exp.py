# usage: python3 rw/exp.py items.json result.json  — items: [{id,name,date,no,total,vat,cat,notes}] → draft+post expense per item
import json,sys,subprocess,os
D=os.path.dirname(os.path.abspath(__file__));IT=json.load(open(sys.argv[1]))
env=dict(os.environ,HPAT='expense-service',HURL='https://platform.rewaatech.com/ar/mfe/accounting/expenses')
def body(x):
    net=round(x['total']-x['vat'],2);tax=bool(x['vat'])
    b={"name":x['name'],"isTaxable":tax,"amount":net,"categoryUlid":x['cat'],"locationIds":[1],"paymentDateTime":x['date']+"T09:00:00.000Z",
       "payments":[{"paymentMethodId":1,"locationId":1,"amount":net,"taxAmount":round(x['vat'],2)}],"paymentType":"paid","expenseType":"single","referenceNumber":x['no'] or '-',"notes":x['notes']}
    if tax: b.update(taxType="TAX_INCLUSIVE",taxId=2)
    return b
ops=[{'m':'POST','u':'expense-service/expenses/draft','body':body(x),'key':x['id'],'show':250} for x in IT]
json.dump(ops,open('/tmp/_e1.json','w'),ensure_ascii=False);subprocess.run(['node',D+'/api2.js','/tmp/_e1.json','/tmp/_r1.json'],env=env,cwd=D,timeout=300)
R={r['key']:r for r in json.load(open('/tmp/_r1.json'))};ops2=[];res={}
for x,o in zip(IT,ops):
    r=R[x['id']]
    if r['status']==201: ops2.append({'m':'PUT','u':f"expense-service/expenses/{r['res']['ulid']}/post",'body':o['body'],'key':x['id'],'show':150});res[x['id']]={'ref':r['res']['expenseNumber']}
    else: res[x['id']]={'err':str(r['res'])[:300]}
if ops2:
    json.dump(ops2,open('/tmp/_e2.json','w'),ensure_ascii=False);subprocess.run(['node',D+'/api2.js','/tmp/_e2.json','/tmp/_r2.json'],env=env,cwd=D,timeout=300)
    for r in json.load(open('/tmp/_r2.json')):
        if r['status']!=200: res[r['key']]['err']='post '+str(r['res'])[:300]
json.dump(res,open(sys.argv[2],'w'),ensure_ascii=False);print(json.dumps(res,ensure_ascii=False))
