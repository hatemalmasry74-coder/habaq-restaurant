// node ponew.js args.json — purchase invoice on new Rewaa UI. args:{sup,no,notes,items:[{sku,qty,cost}],method,amount,go,shot}
(async()=>{const fs=require('fs');const A=JSON.parse(fs.readFileSync(process.argv[2]));const {b,ctx,p}=await require('./lib.js')();p.setDefaultTimeout(10000);
const fin=async(c)=>{try{await b.close()}catch(e){};process.exit(c)};const log=(...a)=>console.log(...a);
p.on('response', async r => { if(/purchase/.test(r.url()) && ['POST','PUT'].includes(r.request().method())) { let t='';try{t=await r.text()}catch(e){} log('RESP',r.status(),r.url().slice(0,90),t.slice(0,250)); } });
try{
await p.goto('https://platform.rewaatech.com/ar/mfe/stock-control/purchase-invoices/new',{waitUntil:'commit',timeout:60000}).catch(()=>{});await p.waitForTimeout(20000);
const sup=p.locator('#ui-autocomplete-input-1');await sup.click();await sup.fill(A.sup);await p.waitForTimeout(3500);await p.locator('[role=option]').filter({hasText:A.sup}).first().click();await p.waitForTimeout(1500);log('sup ok');
const inv=p.locator('label').filter({hasText:'رقم فاتورة المورد'}).locator('xpath=..').locator('input').first();
await p.getByLabel('رقم فاتورة المورد').fill(A.no).catch(async()=>{await inv.fill(A.no)});log('no ok');
await p.locator('textarea').first().fill(A.notes.slice(0,200));
for(const it of A.items){const s=p.getByPlaceholder('أدخل اسم المنتج أو رمز SKU').or(p.locator('input').filter({has:p.locator('xpath=.')}).nth(99));
  const box=p.locator('input[id^=ui-autocomplete-input]').nth(1);await box.click();await box.fill(it.sku);await p.waitForTimeout(4000);
  await p.locator('[role=option]').filter({hasText:it.sku}).first().click();await p.waitForTimeout(3000);log('added',it.sku);}
const rows=await p.evaluate(()=>[...document.querySelectorAll('tr')].map(r=>r.innerText.replace(/\s+/g,' ').slice(0,120)));log('rows',rows.join(' || '));
for(const it of A.items){const row=p.locator('tr').filter({hasText:it.sku}).first();const ins=row.locator('input[type=text]');log('row inputs',await ins.count(),await ins.evaluateAll(es=>es.map(e=>e.value)));
  const q=ins.nth(0);await q.click();await q.fill(String(it.qty));await q.press('Tab');await p.waitForTimeout(800);
  const c=ins.nth(A.costIdx??2);await c.click();await c.fill(String(it.cost));await c.press('Tab');await p.waitForTimeout(1200);
  log('row after',(await row.innerText()).replace(/\s+/g,' '));}
const t=await p.evaluate(()=>document.body.innerText);const i=t.indexOf('الإجمالي (شامل الضريبة)');log('TOT',t.slice(i,i+400).replace(/\n+/g,' | '));
await p.screenshot({path:A.shot,fullPage:true});
if(A.go){ await p.getByText(/^(حدد|اختر) طريقة$/).first().click();await p.waitForTimeout(1500);await p.locator('[role=option]').filter({hasText:A.method}).first().click();await p.waitForTimeout(1000);
  const amt=p.locator("xpath=(//*[normalize-space(text())='المبلغ المدفوع']/following::input[1])[1]");let AMT=A.amount; if(AMT==='auto'){const tt=await p.evaluate(()=>document.body.innerText);const m=tt.match(/الإجمالي \(شامل الضريبة\)\s*\n?\s*([\d.,]+)/);AMT=m?m[1].replace(/,/g,''):'';console.log('auto amount',AMT);}
await amt.fill(String(AMT));await amt.press('Tab');await p.waitForTimeout(1500);
  const t2=await p.evaluate(()=>document.body.innerText);const j=t2.indexOf('معلومات الدفع');log('PAY',t2.slice(j,j+300).replace(/\n+/g,' | '));
  await p.screenshot({path:A.shot.replace('.png','_pay.png'),fullPage:true});
  if(A.submit){await p.evaluate(()=>{const b=[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='إتمام'&&b.offsetParent).pop();b.click();});log('clicked');await p.waitForTimeout(8000);
   const cf=p.locator('[role=dialog] button').filter({hasText:/إتمام|تأكيد|نعم/});if(await cf.count()){await cf.last().click();await p.waitForTimeout(8000);} log('AT',p.url());}}
}catch(e){log('ERR',e.message.split('\n')[0]);await p.screenshot({path:A.shot}).catch(()=>{});await fin(1)}
await fin(0);})();
