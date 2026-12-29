(async()=>{const {b,ctx,p}=await require('./lib.js')();p.setDefaultTimeout(20000);const GO=process.argv[3]==='go';
p.on('response',async r=>{const u=r.url();if(/stock-adjust|import|reconcil/i.test(u)&&r.request().method()!=='GET'){let t='';try{t=await r.text()}catch(e){};console.log('RESP',r.request().method(),r.status(),u.slice(0,120),t.slice(0,300))}});
await p.goto('https://platform.rewaatech.com/ar/mfe/stock-control/stock-adjustments?stockAdjustment=1',{waitUntil:'commit',timeout:60000}).catch(()=>{});await p.waitForTimeout(20000);
await p.locator('input[type=file]').last().setInputFiles(process.argv[2]);await p.waitForTimeout(8000);
const btn=p.locator('button').filter({hasText:'التالي'}).last();if(await btn.count())await btn.click().catch(()=>{});await p.waitForTimeout(15000);
await p.locator('button').filter({hasText:'إكمال العملية'}).last().click();await p.waitForTimeout(12000);console.log('URL',p.url());const t=(await p.evaluate(()=>document.body.innerText)).replace(/\n+/g,' | ');const i=t.indexOf('مراجعة');console.log(t.slice(Math.max(0,i),i+3000));
await p.screenshot({path:'../../unitfix/vreview.png',fullPage:true});
if(GO){await p.locator('button').filter({hasText:'تأكيد العملية'}).last().click();await p.waitForTimeout(15000);console.log('CONFIRMED URL',p.url());await p.screenshot({path:'../../unitfix/vdone.png'});}
await b.close();process.exit(0)})().catch(e=>{console.log('ERR',e.message);process.exit(1)});
