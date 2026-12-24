// node retnew.js args.json — purchase return (new Rewaa UI). args:{po,rows:[{sku,qty}],notes,settle:'now'|'later',go,shot}
(async()=>{const fs=require('fs');const A=JSON.parse(fs.readFileSync(process.argv[2]));const {b,ctx,p}=await require('./lib.js')();p.setDefaultTimeout(10000);
const fin=async(c)=>{try{await b.close()}catch(e){};process.exit(c)};
p.on('response', async r => { if(/return/.test(r.url()) && ['POST','PUT'].includes(r.request().method())) { let t='';try{t=await r.text()}catch(e){} console.log('RESP',r.status(),r.url().slice(0,90),t.slice(0,300)); } });
try{
await p.goto('https://platform.rewaatech.com/ar/mfe/stock-control/return-invoices/new?sourceInvoiceNumber='+A.po,{waitUntil:'commit',timeout:60000}).catch(()=>{});await p.waitForTimeout(22000);
await p.locator('textarea').first().fill(A.notes.slice(0,100));
for(const r of A.rows){const row=p.locator('tr').filter({hasText:r.sku}).first();const q=row.locator('input[type=text]').first();await q.click();await q.fill(String(r.qty));await q.press('Tab');await p.waitForTimeout(1200);}
const rs=p.locator('input[name=ri-payment-timing]');try{await rs.nth(A.settle==='now'?0:1).check({force:true,timeout:5000});}catch(e){console.log('radio fallback',await rs.count());const ok=await p.evaluate((n)=>{const i=document.querySelectorAll('input[name=ri-payment-timing]')[n];i.scrollIntoView();i.click();if(!i.checked){(i.closest('label')||i.parentElement).click()}return i.checked},A.settle==='now'?0:1);console.log('radio dom',ok);}await p.waitForTimeout(2500);
if(A.settle==='now'){ await p.getByText('اختر طريقة').first().click();await p.waitForTimeout(1500);
  const opts=await p.locator('[role=option],li[role=option],.p-dropdown-item,[role=listbox] *').allInnerTexts();console.log('opts',[...new Set(opts.map(x=>x.trim()).filter(Boolean))].slice(0,12).join('|'));
  await p.locator('[role=option]').filter({hasText:A.method||'نقدي'}).first().click();await p.waitForTimeout(1200);
  let AMT=A.amount; if(AMT==='auto'){const tt=await p.evaluate(()=>document.body.innerText);const m=tt.match(/الإجمالي \(شامل الضريبة\)\s*\n?\s*([\d.,]+)/);AMT=m?m[1].replace(/,/g,''):'';console.log('auto amount',AMT);}
const amt=p.locator("xpath=(//*[normalize-space(text())='المبلغ المدفوع']/following::input[1])[1]");await amt.click();await amt.fill(String(AMT));await amt.press('Tab');await p.waitForTimeout(1200);}
const t=await p.evaluate(()=>document.body.innerText);const i=t.indexOf('إضافة خصم');console.log('FORM',t.slice(i,i+500).replace(/\n+/g,' | '));
console.log('visible inputs',await p.evaluate(()=>[...document.querySelectorAll('input,[role=combobox],select')].filter(e=>e.offsetParent).map(e=>(e.getAttribute('name')||e.getAttribute('role')||e.type)+':'+(e.value||'')).join(', ')));
try{const d=p.locator('button[aria-label="فتح منتقي التاريخ"]').filter({hasText:'تاريخ استحقاق السداد'}).first();await d.click();await p.waitForTimeout(2000);await p.screenshot({path:A.shot.replace('.png','_cal.png')});
 const c=p.getByRole('gridcell',{name:'24',exact:true}).or(p.getByRole('button',{name:'24',exact:true})).first(); if(await c.count()){await c.click();} else {await p.mouse.click(254,673);}
 await p.waitForTimeout(1200);await p.keyboard.press('Escape');console.log('due', (await p.evaluate(()=>document.body.innerText)).match(/تاريخ استحقاق السداد[^\n]*\n?[^\n]*\n?[^\n]*/)?.[0]?.replace(/\n/g,' '));}catch(e){console.log('due err',e.message.split('\n')[0])}
await p.screenshot({path:A.shot,fullPage:true});
console.log('savebtns',await p.evaluate(()=>[...document.querySelectorAll('button')].filter(b=>/حفظ/.test(b.innerText)).map(b=>[b.innerText.trim(),b.disabled,b.getAttribute('aria-disabled'),!!b.offsetParent,b.className.slice(0,40)].join('~')).join(' | ')));
if(A.go){await p.evaluate(()=>{const b=[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()==='حفظ'&&b.offsetParent)[0];b.click();});console.log('clicked');await p.waitForTimeout(8000);
 const cf=p.locator('[role=dialog] button').filter({hasText:/حفظ|تأكيد|نعم|إتمام/});if(await cf.count()){await cf.last().click();await p.waitForTimeout(8000);} console.log('AT',p.url());}
}catch(e){console.log('ERR',e.message.split('\n')[0]);await p.screenshot({path:A.shot}).catch(()=>{});await fin(1)}
await fin(0);})();
