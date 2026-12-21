from urllib.parse import urlparse
import time
from playwright.sync_api import sync_playwright
import shutil
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("google-chrome"))
    for w in [320,375,390,430,768,1440]:
        p = browser.new_page(viewport={"width":w,"height":850},has_touch=w<800,is_mobile=w<800,reduced_motion="reduce")
        errors=[]
        p.on("pageerror",lambda e: errors.append(type(e).__name__))
        p.route('https://**',lambda route: route.continue_() if urlparse(route.request.url).netloc=='aevkone.github.io' else route.abort())
        for attempt in range(10):
            response=p.goto("https://aevkone.github.io/drevo/?check=66b8ce4-"+str(attempt),timeout=45000)
            if response.status==200 and p.evaluate("Object.keys(window.FAMILY_BIO||{}).length===159 && !document.querySelector('#archive')"):
                break
            time.sleep(8)
        else:
            raise RuntimeError('New publication has not reached the test location')
        p.wait_for_selector('#canvas .node[data-pid]',timeout=8000)
        p.evaluate("document.fonts.ready")
        p.wait_for_timeout(650)
        if w in (375,430): p.emulate_media(color_scheme='dark')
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
        for selector in ['.opening h1','.doors','.folio nav','#facts']:
            assert p.locator(selector).evaluate('(n)=>n.scrollWidth<=n.clientWidth+2'), selector
        if w in (390,1440):
            p.set_default_timeout(15000)
            card=p.locator('#canvas .node[data-pid="ESK"] .card').first
            if w==390: card.tap()
            else: card.click()
            p.wait_for_selector('#panel.open')
            p.locator('#pDocs a').click()
            p.wait_for_selector('#scanView[open]')
            p.wait_for_function('document.querySelector("#scanImg").naturalWidth>0')
            p.locator('#scanClose').click()
            p.locator('#showLine').click()
            p.wait_for_selector('#lineNote:not([hidden])')
            p.locator('#lineList').click()
            p.wait_for_selector('#branchView[open]')
            p.keyboard.press('Escape')
            p.locator('#lineOpen').click()
            p.wait_for_selector('#panel.open')
            p.locator('#pFam .pf-link').first.click()
            p.locator('#panelClose').click()
            p.wait_for_selector('#panel.open',state='detached')
            print("scan, family, line and close passed")
        assert not errors and result['count']==result['expected']
        assert result['widths'][0]<=w+1 and not result['overlap']
        if w in (390,1440):
            count=p.evaluate("""() => {
              let n=0;
              for (let node of document.querySelectorAll('#canvas .node[data-pid]')){
                const id=node.dataset.pid;
                node.dispatchEvent(new MouseEvent('click',{bubbles:true}));
                if (!FAMILY_BIO[id] || (document.querySelector('#pBio .p-bio-t')?.textContent||'')!==(FAMILY_BIO[id]||'').trim()) throw Error('Biography missing');
                if (!!document.querySelector('#pDocs a')!==!!FAMILY_SRC[id].scans?.length) throw Error('Attachment mismatch');
                if (document.querySelector('.panel-box').scrollWidth>document.querySelector('.panel-box').clientWidth+2) throw Error('Panel overflow');
                if (document.querySelector('#panel.open') && document.querySelector('#pName').textContent===FAMILY_PEOPLE[id].name) n++;
                window.dispatchEvent(new PopStateEvent('popstate'));
              }
              return n;
            }""")
            print("cards",count,"errors",len(errors),flush=True)
            assert count==result["expected"] and not errors
        p.close()
    browser.close()
