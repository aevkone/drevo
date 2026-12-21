from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("google-chrome"))
    for w in [320,375,390,430,768,1440]:
        p = browser.new_page(viewport={"width":w,"height":850},has_touch=w<800,is_mobile=w<800,reduced_motion="reduce")
        errors=[]
        p.on("pageerror",lambda e: errors.append(type(e).__name__))
        p.route('https://**',lambda route: route.abort())
        p.goto(Path('index.html').resolve().as_uri())
        p.wait_for_selector('#canvas .node[data-pid]',timeout=8000)
        p.evaluate("document.fonts.ready")
        result=p.evaluate("""() => {
          const ids=Object.keys(FAMILY_BASE.P), nodes=document.querySelectorAll('#canvas .node[data-pid]'), rects=[], invalid=[];
          const widths=[document.documentElement.scrollWidth,innerWidth];
          for (let n of nodes) {
            let r=n.querySelector('rect.card').getBoundingClientRect();
            if(rects.some(b=>r.left<b.right-.1&&r.right>b.left+.1&&r.top<b.bottom-.1&&r.bottom>b.top+.1)) invalid.push(1);
            rects.push(r);
          }
          return {count:nodes.length,expected:ids.length,overlap:invalid.length,widths,view:document.querySelector('#canvas svg').viewBox.baseVal.width};
        }""")
        print(w,result,flush=True)
        assert not errors and result['count']==result['expected']
        assert result['widths'][0]<=w+1 and not result['overlap']
        if w in (390,1440):
            count=p.evaluate("""() => {
              let n=0;
              for (let node of document.querySelectorAll('#canvas .node[data-pid]')){
                const id=node.dataset.pid;
                node.dispatchEvent(new MouseEvent('click',{bubbles:true}));
                if(!document.querySelector('#panel.open'))node.dispatchEvent(new MouseEvent('click',{bubbles:true}));
                if (document.querySelector('#panel.open') && document.querySelector('#pName').textContent===FAMILY_PEOPLE[id].name) n++;
                window.dispatchEvent(new PopStateEvent('popstate'));
              }
              return n;
            }""")
            print("cards",count,"errors",len(errors),flush=True)
            assert count==result["expected"] and not errors
        p.close()
    browser.close()
