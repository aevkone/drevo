import hashlib,urllib.request,urllib.parse,io
from PIL import Image
for title,slug in [('Казань,_устье_реки_Казанки.jpg','kazan'),('Approaching_the_Kama.jpg','kama')]:
    h=hashlib.md5(title.encode()).hexdigest()
    url='https://upload.wikimedia.org/wikipedia/commons/'+h[0]+'/'+h[:2]+'/'+urllib.parse.quote(title)
    im=Image.open(io.BytesIO(urllib.request.urlopen(url,timeout=25).read()))
    im.thumbnail((1400,1400))
    im.convert('RGB').save('edition/'+slug+'.jpg',quality=93)
    im.thumbnail((600,600));im.convert('RGB').save('edition/'+slug+'-s.jpg',quality=85)
