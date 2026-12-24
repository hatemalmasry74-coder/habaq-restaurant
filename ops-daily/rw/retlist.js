(async()=>{const {b,ctx,p}=await require('./lib.js')();
await p.goto('https://platform.rewaatech.com/ar/mfe/stock-control/return-invoices',{waitUntil:'commit',timeout:60000}).catch(()=>{});await p.waitForTimeout(20000);
console.log((await p.evaluate(()=>[...document.querySelectorAll('tr')].slice(0,8).map(r=>r.innerText.replace(/\s+/g,' ')).join('\n'))));await b.close();process.exit(0)})();
