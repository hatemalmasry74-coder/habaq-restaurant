import sys, json
sys.path.insert(0, '/home/user/habaq-restaurant/tools/ops-training-video')
from build import fetch_font
from playwright.sync_api import sync_playwright
R = [("m5-r1-ice","🧊","الثلج اللي في مشروبك","أكل ولا لأ؟"),
     ("m5-r2-milk","🥛","إبريق الحليب على البار","يقعد قد إيه؟"),
     ("m5-r3-calibration","🌡️","الترمومتر بتاعك","بيكدب عليك؟"),
     ("m5-r4-ccp","🎯","يعني إيه","نقطة تحكم حرجة؟"),
     ("m5-r5-fake-log","📋","سجل أرقامه مثالية…","مصيبة!"),
     ("m5-r6-burger","🍔","برجر ميديم؟","لأ!"),
     ("m5-r7-corrective","⚠️","الحرارة عدّت الحد…","الموظف يعمل إيه؟"),
     ("m5-r8-why","👨‍🍳","الشيف غاب النهارده…","أكلك آمن؟")]
import pathlib; d = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()  # holds cover.html, thumb.html and hatem5.jpg
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
    pg = b.new_page(viewport={'width':1080,'height':1920})
    pg.route("**/fonts.g*/**", fetch_font)
    for rid, ic, t1, t2 in R:
        pg.goto(f'file://{d}/cover.html'); pg.wait_for_load_state('networkidle')
        pg.evaluate("""([ic,t1,t2])=>{ic_.textContent=ic; const a=document.getElementById('t1'),c=document.getElementById('t2');
          a.textContent=t1; c.textContent=t2;
          for(const [el,v] of [[a,92],[c,112]]){let s=v; el.style.fontSize=s+'px'; while(el.scrollWidth>el.clientWidth && s>48){s-=3; el.style.fontSize=s+'px'}}
        }""".replace('ic_','document.getElementById("ic")'), [ic,t1,t2])
        pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(d/f'{rid}-cover.jpg'), type='jpeg', quality=92)
    pg.set_viewport_size({'width':1280,'height':720})
    pg.goto(f'file://{d}/thumb.html'); pg.wait_for_load_state('networkidle'); pg.evaluate("document.fonts.ready")
    pg.screenshot(path=str(d/'m5-youtube-thumb.jpg'), type='jpeg', quality=92)
    b.close()
