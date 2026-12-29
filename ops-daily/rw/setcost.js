// node setcost.js items.json  items=[{pid,cost,go}]
(async()=>{const fs=require('fs');const A=JSON.parse(fs.readFileSync(process.argv[2]));const {b,ctx,p}=await require('./lib.js')();p.setDefaultTimeout(15000);
let last=null;p.on('response',async r=>{const u=r.url();if(/inventory-service\/products\/\d+/.test(u)&&['PUT','PATCH','POST'].includes(r.request().method())){let t='';try{t=await r.text()}catch(e){};last=r.status();console.log('RESP',r.request().method(),r.status(),u.slice(-40),t.slice(0,160))}});
for(const it of A){last=null;
 await p.goto('https://platform.rewaatech.com/ar/mfe/inventory/products/'+it.pid,{waitUntil:'commit',timeout:60000}).catch(()=>{});await p.waitForTimeout(20000);
 const inp=p.locator("xpath=(//*[contains(normalize-space(text()),'متوسط سعر التكلفة')]/following::input[1])[1]");
 const old=await inp.inputValue().catch(()=>'?');
 await inp.click({clickCount:3});await inp.fill(String(it.cost));await inp.press('Tab');await p.waitForTimeout(800);
 console.log('ITEM',it.pid,it.name||'','old',old,'new',await inp.inputValue());
 if(it.go){await p.evaluate(()=>{const bs=[...document.querySelectorAll('button')].filter(x=>x.offsetParent&&/^(حفظ|حفظ التغييرات|تحديث)$/.test(x.innerText.trim()));bs[bs.length-1]?.click();});
   for(let i=0;i<20&&last===null;i++) await p.waitForTimeout(1000);
   if(last===null){console.log('NOSAVE');await p.screenshot({path:'../../unitfix/setcost_'+it.pid+'.png'});}}
}
await b.close();process.exit(0)})().catch(e=>{console.log('ERR',e.message);process.exit(1)});
