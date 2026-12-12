from playwright.sync_api import sync_playwright
from PIL import Image
import sys,threading,os,shutil,http.server
from pathlib import Path
if len(sys.argv)>1:
    url=sys.argv[1]
else:
    httpd=http.server.ThreadingHTTPServer(('127.0.0.1',0), http.server.SimpleHTTPRequestHandler)
    threading.Thread(target=httpd.serve_forever,daemon=True).start()
    url='http://127.0.0.1:%s/'%httpd.server_port
def shot(p,name):
    if len(sys.argv)>1:return
    img='edition/'+name+'.jpg'
    p.screenshot(path=img,quality=85)
    im=Image.open(img);im.thumbnail((1040,940));im.save(img,quality=90)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("google-chrome"),headless=True)
    for width,height in [(1440,940),(390,844),(320,680),(768,1024)]:
        p=browser.new_page(viewport=dict(width=width,height=height),is_mobile=width<800,has_touch=width<800,reduced_motion='reduce')
        p.set_default_timeout(6500)
        errors=[]
        p.on("pageerror",lambda e: errors.append(str(e)))
        p.goto(url,wait_until='load')
        p.evaluate("document.fonts.ready")
        shot(p,'home'+str(width))
        def dims():
            return p.evaluate("({w:document.documentElement.scrollWidth,n:document.querySelectorAll('#canvas .node').length,years:document.querySelectorAll('.years button').length, y:document.querySelector('.folio').offsetHeight})")
        d=dims()
        print('RESULT',width,d,errors)
        assert not errors and d['w']<=width+1 and d['n']>=159 and d['years']==6
        p.locator('.doors a').first.click()
        shot(p,'chapter'+str(width))
        for ix in range(6):
            p.locator('.years button').nth(ix).click()
            assert p.locator('.chronicle article:visible').get_attribute('data-period')==p.locator('.years button').nth(ix).inner_text()
            assert dims()['w']<=width+1
        p.locator('.turns button').last.click()
        p.wait_for_url('**/#edition')
        shot(p,'book'+str(width))
        assert p.locator('.ed-links a[download]').get_attribute('href')=='edition/Skirgailo.pdf'
        p.locator('#faZoom').click()
        p.locator('#scanView').wait_for(state="visible")
        p.locator('#scanClose').click()
        p.locator('#findInput').fill('Скиргайло')
        p.locator('#findList').wait_for(state='visible')
        p.locator('#findInput').press('Enter')
        p.locator('#canvas .node.found').first.wait_for(state='attached')
        assert not errors,errors
        print('OK',width,'all chapters, book, scan, search')
        p.close()
    if len(sys.argv)==1:
        p=browser.new_page(viewport=dict(width=1200,height=700),reduced_motion="reduce")
        p.goto(url,wait_until="load")
        p.evaluate("document.fonts.ready")
        p.add_style_tag(content='.folio .colophon{visibility:hidden}.folio{min-height:630px}.opening{padding-block:30px}')
        p.screenshot(path="edition/preview.jpg",quality=90,clip=dict(x=0,y=0,width=1200,height=630))
        p.goto(url+'#year-1861')
        p.locator('article[data-period="1861"]:visible').wait_for()
        p.locator('article[data-period="1861"] .fa-go').click()
        p.locator('#canvas .node.found[data-pid="OSA"]').wait_for(state="attached")
        p.locator('#lineOpen').click()
        p.locator('#pName').wait_for(state='visible')
        assert 'Осип' in p.locator('#pName').inner_text()
        print('OK 1861 to Osip, panel open')
    browser.close()