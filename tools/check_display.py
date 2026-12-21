from urllib.parse import urlparse
import time
from playwright.sync_api import sync_playwright
import shutil
with sync_playwright() as pw:
    # A cold launch with image requests failing must still paint each original miniature.
    def blocked_images(engine,name):
        for width in [390,1440]:
            page=engine.new_page(viewport={"width":width,"height":844},reduced_motion="reduce")
            page.set_default_timeout(12000)
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.on("requestfailed",lambda req: print('failed',req.url[:88],flush=True))
            page.route("https://**",lambda r: r.abort() if "/img/" in r.request.url or urlparse(r.request.url).netloc!="aevkone.github.io" else r.continue_())
            page.goto("https://aevkone.github.io/drevo/?check=cold661643c",wait_until="domcontentloaded",timeout=45000)
            page.locator("#tourClose").click()
            page.wait_for_function('document.querySelectorAll("img[data-quick]").length===8 && Array.from(document.querySelectorAll("img[data-quick]")).every(a=>a.complete&&a.naturalWidth>150)')
            for year in ['1908','1861','1699','1945']:
                page.locator(".years button",has_text=year).click()
                img=page.locator('article:not([hidden]) .doc-detail img')
                print(name,width,year,img.is_visible(),img.evaluate("""a=>[a.src.slice(0,39),a.naturalWidth,a.getBoundingClientRect().toJSON(),getComputedStyle(a).visibility,a.closest("article").getBoundingClientRect().toJSON(),a.dataset.quality]"""), errors,flush=True)
                result=img.is_visible() and img.evaluate("a=>a.naturalWidth>150 && a.src.startsWith('data:image/')")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
            page.locator("#faImg").click()
            page.wait_for_selector("#scanRetry:visible")
            assert page.locator("#scanImg").evaluate("a=>a.naturalWidth>150")
            page.unroute("https://**")
            page.locator("#scanRetry").click()
            page.wait_for_function("document.querySelector('#scanImg').dataset.quality==='full'")
            page.locator('#scanClose').click()
            print(name,width,'network blocked, inline pictures and retry passed',errors,flush=True)
            assert not errors
            page.close()
    with pw.chromium.launch(executable_path=shutil.which("google-chrome")) as chrome:
        blocked_images(chrome,"Chromium")
    import subprocess,sys
    subprocess.run([sys.executable,'-m','playwright','install','--with-deps','webkit'],check=True)
    with pw.webkit.launch() as safari_engine:
        blocked_images(safari_engine,"WebKit")
