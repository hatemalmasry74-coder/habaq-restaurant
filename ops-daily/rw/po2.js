// usage: node po2.js args.json  — credit/paid PO; rows located by SKU. args: {sup,date:{y,m,d},due:{y,m,d},no,notes,items:[{sku,qty,cost}],later:true,go,shot}
(async () => {
  const fs=require('fs');const A=JSON.parse(fs.readFileSync(process.argv[2]));const {b,ctx,p}=await require('./lib.js')();const pick=require('./calpick.js');
  p.setDefaultTimeout(9000);
  p.on('response', async r => { if(/purchase-order|stock-control/.test(r.url()) && ['POST','PUT'].includes(r.request().method())) { let t='';try{t=await r.text()}catch(e){} console.log('RESP',r.status(),r.url().slice(0,100),t.slice(0,300)); } });
  const step=async(n,f)=>{try{const x=await f();console.log('ok',n,x||'')}catch(e){console.log('FAIL',n,e.message.split('\n')[0])}};
  await p.goto('https://platform.rewaatech.com/invoices/purchase-order/create/v2',{waitUntil:'commit',timeout:60000}).catch(()=>{});
  await p.waitForTimeout(15000);
  console.log('cals',await p.evaluate(()=>[...document.querySelectorAll('p-calendar')].map(c=>c.getAttribute('formcontrolname')).join(',')));
  await step('sup',async()=>{ const s=p.locator('p-autocomplete[formcontrolname=supplier] input'); await s.click(); await s.fill(A.sup); await p.waitForTimeout(3000); await p.locator('li').filter({hasText:A.sup}).first().click(); await p.waitForTimeout(1500);});
  await step('invno',async()=>{ await p.locator('input[formcontrolname=supplierInvoiceNumber]').fill(A.no);});
  if(A.notes) await step('notes',async()=>{ await p.locator('textarea').first().fill(A.notes);});
  for(const it of A.items){
    await step('prod '+it.sku,async()=>{ const pv=p.locator('input[placeholder="أدخل اسم المنتج أو رمز SKU"]'); await pv.click(); await pv.fill(it.sku); await p.waitForTimeout(4000); await p.locator('li').filter({hasText:it.sku}).first().click(); await p.waitForTimeout(3500);});
  }
  for(const it of A.items){
    await step('row '+it.sku,async()=>{ const row=p.locator('tr').filter({hasText:it.sku}).first();
      const q=row.locator('input[formcontrolname=newQuantity]'); await q.click(); await q.fill(String(it.qty)); await q.press('Tab'); await p.waitForTimeout(800);
      const c=row.locator('input[formcontrolname=cost]'); await c.click(); await c.fill(String(it.cost)); await c.press('Tab'); await p.waitForTimeout(1200);
      return await row.innerText(); });
  }
  const cals=await p.evaluate(()=>[...document.querySelectorAll('p-calendar')].map(c=>c.getAttribute('formcontrolname')));
  const dateName=cals.find(n=>n&&/issue|creat|date/i.test(n)&&!/due|deliv/i.test(n));
  if(dateName) await step('date '+dateName,async()=>await pick(p,p.locator(`p-calendar[formcontrolname=${dateName}]`).first(),A.date));
  if(A.later) await step('later',async()=>{ const rs=await p.locator('p-radiobutton').all(); console.log('   radios',rs.length); const r=rs[rs.length-1]; await r.scrollIntoViewIfNeeded(); await r.locator('.p-radiobutton-box').first().click(); await p.waitForTimeout(2500); return await p.evaluate(()=>[...document.querySelectorAll('p-radiobutton input')].map(i=>i.checked).join(','));});
  await step('due',async()=>{ const cs=await p.locator('p-calendar[formcontrolname=paymentDueDate]').all(); for(const c of cs){ if(await c.isVisible()) return await pick(p,c,A.due); } });
  await step('deliv',async()=>{ const cs=await p.locator('p-calendar[formcontrolname=deliveryDate]').all(); for(const c of cs){ if(await c.isVisible()) return await pick(p,c,A.date); } });
  await p.keyboard.press('Escape');await p.waitForTimeout(800);
  await p.screenshot({path:A.shot,fullPage:true}); fs.writeFileSync(A.shot+'.txt',await p.evaluate(()=>document.body.innerText));
  if(A.go) await step('submit',async()=>{ const bt=p.locator('button').filter({hasText:'إتمام'}).last(); console.log('   enabled',await bt.isEnabled()); await bt.click(); await p.waitForTimeout(6000);
     const cf=p.locator('button').filter({hasText:/^\s*(إتمام|تأكيد|نعم)/}); if(await cf.count()>1){ await cf.last().click(); } await p.waitForTimeout(9000); await p.screenshot({path:A.shot.replace('.png','_done.png')}); });
  console.log('AT',p.url()); await b.close();
})().catch(e=>console.log('ERR',e.message));
