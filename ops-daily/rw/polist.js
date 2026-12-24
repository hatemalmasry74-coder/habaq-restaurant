(async()=>{const {b,ctx,p}=await require('./lib.js')();p.setDefaultTimeout(9000);
await p.goto('https://platform.rewaatech.com/invoices/purchase-orders/v2',{waitUntil:'commit',timeout:60000}).catch(()=>{});await p.waitForTimeout(15000);
const rows=await p.evaluate(()=>[...document.querySelectorAll('tr')].slice(0,12).map(r=>r.innerText.replace(/\s+/g,' ').trim()));console.log(rows.join('\n'));
const r=p.locator('tr').filter({hasText:'PO-35'}).first();
if(await r.count()){await r.locator('a,td').first().click();await p.waitForTimeout(9000);console.log('URL',p.url());console.log((await p.evaluate(()=>document.body.innerText)).replace(/\n+/g,' | ').slice(0,3500));}
await b.close();})();
