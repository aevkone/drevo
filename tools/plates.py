import io,json,urllib.request as u
from PIL import Image
for vol,num in [('1347/1/1',63), ('1349/1/29',97), ('1347/1/15',64), ('1347/1/11',146)]:
    try:
        vs=json.load(u.urlopen('https://www.epaveldas.lt/vepis-api/internal/findById?id='+vol,timeout=12))
        url=next(x for x in vs['resourcesFull'] if x.rsplit('/',1)[1].startswith('%04d-'%num))
        if not url.startswith('https://') or not u.urlparse(url).hostname.endswith('.epaveldas.lt'): continue
        im=Image.open(io.BytesIO(u.urlopen(url,timeout=15).read())).convert('L')
        im.thumbnail((2600,2100))
        im.save('edition/scan%d.jpg'%num,quality=87)
        im.thumbnail((1040,850))
        im.save('edition/mini%d.jpg'%num,quality=85)
    except Exception as e: print('scan failed',vol,num,str(e)[:100])
