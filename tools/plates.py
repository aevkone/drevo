from PIL import Image
import io,urllib.request as u
from concurrent.futures import ThreadPoolExecutor
def get(pair):
    i,n=pair
    try:
        url='https://archive.org/download/russianempirecertificatesofconviction1903volume%d/page/n%d.jpg'%(i,n)
        a=Image.open(io.BytesIO(u.urlopen(url,timeout=32).read())).convert('L')
        a.thumbnail((3100,2650));a.save('edition/volume%d.jpg'%i,quality=88)
        a.thumbnail((1150,990));a.save('edition/view%d.jpg'%i,quality=90)
    except Exception as e: print('failed',e)
with ThreadPoolExecutor(2) as pool:list(pool.map(get,[(1,152),(2,143)]))