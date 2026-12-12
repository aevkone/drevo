from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.utils import simpleSplit
from pathlib import Path
import json
from PIL import Image
import fitz
D=Path('edition')
W,H=480,710
P='#FAF5E9'; G='#102E28'; A='#A76C3D'; B='#E6C58A'; K='#24372E'; M='#635C4F'; R='#D4C1A1'
for f,i in zip('IRBS','0124'):fm.registerFont(TTFont(f,'fonts/f'+i+'.ttf'))
C=canvas.Canvas(str(D/'Skirgailo.pdf'),pagesize=(W,H),pageCompression=1)
C.setTitle('Скиргайло. Как его звали дома?')
C.setAuthor('Семейный архив Скиргайло')
C.setSubject('Документальная повесть. От Антогине до Буинска и Китрюма')
def ink(c):C.setFillColor(HexColor(c))
def rect(x,y,w,h,c):ink(c);C.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,z,t,c=R,w=.65):
    C.setLineWidth(w);C.setStrokeColor(HexColor(c));C.line(x,H-y,z,H-t)
def txt(x,y,s,f='R',sz=18,c=K,align='l',gap=0):
    width=fm.stringWidth(s,f,sz)+gap*max(len(s)-1,0)
    x-=width*({'l':0,'r':1,'c':.5}[align])
    assert x>=-1 and x+width<=W+1,(n,s,x,width)
    ink(c);t=C.beginText(x,H-y);t.setFont(f,sz);t.setCharSpace(gap);t.textOut(s);t.setCharSpace(0);C.drawText(t)
def mid(y,s,f='R',sz=18,c=K,gap=0):txt(240,y,s,f,sz,c,'c',gap)
def mark(x,y,size=1,c=A):
    C.saveState();C.translate(x,H-y);C.scale(size,size);C.setStrokeColor(HexColor(c));C.setLineWidth(1.05)
    C.line(0,-18,0,13)
    for k in (-1,1):
        C.bezier(0,-12,k*19,-7,k*19,7,0,20)
        C.bezier(0,-8,k*3,0,k*11,0,k*11,4)
        C.line(0,3,k*6,10)
        C.bezier(0,-16,k*4,-16,k*7,-17,k*10,-19)
    C.restoreState()
def page(i,dark=False):
    global n,fg,sub,rule
    n=i;fg,sub,rule=(P,B,'#607770') if dark else (G,A,R)
    rect(0,0,W,H,G if dark else P);C.bookmarkPage('p'+str(n))
    if n not in (1,28):
        line(43,657,437,657,rule)
        txt(43,679,'СКИРГАЙЛО', 'B',10,sub,gap=1.6);txt(437,679,'%02d'%i,'B',14,fg,'r')
        if i!=2:
            mid(679,'К оглавлению','I',13,fg)
            C.linkRect('', 'p2',(190,20,290,51),relative=0,thickness=0)
def heading(k,t):
    txt(43,48,k,'B',11,sub,gap=1.25)
    sz=min(40,393/fm.stringWidth(t,'B',1));txt(42,103,t,'B',sz,fg)
    C.addOutlineEntry(t,'p'+str(n),level=0)
def layout(s,w,z,f):
    out=[]
    for p in s.split('\n'):
        ll=simpleSplit(p,f,z,w)
        if len(ll)>1 and len(ll[-1])<8:
            prev,sep,word=ll[-2].rpartition(' ')
            if sep and fm.stringWidth(word+' '+ll[-1],f,z)<w:ll[-2:]=[prev,word+' '+ll[-1]]
        out.append(ll)
    return out
def prose(s,y,bottom=638,x=44,w=392,z=19,f='R',c=None,lead=1.27):
    while True:
        lines=layout(s,w,z,f);h=(sum(map(len,lines))-1)*z*lead+z*.59*(len(lines)-1)
        if y+h<=bottom:break
        z-=.15
        assert z>13,(n,z,h,s[:18])
    print("page",n,"size",round(z,1),"end",round(y+h))
    for para in lines:
        for l in para:
            txt(x,y,l,f,z,c or fg);y+=z*lead
        y+=z*.59
    return y
def photo(path,x,y,w,h,fx=.5,fy=.5):
    iw,ih=Image.open(path).size;r=max(w/iw,h/ih)
    C.saveState();p=C.beginPath();p.rect(x,H-y-h,w,h);C.clipPath(p,stroke=0)
    C.drawImage(str(path),x-(iw*r-w)*fx,H-y-ih*r+(ih*r-h)*fy,iw*r,ih*r);C.restoreState()
def detail(path,ref,box,x,y,w):
    iw,ih=Image.open(path).size
    a,b,d,e=box;h=w*(e-b)/(d-a)
    C.saveState();p=C.beginPath();p.rect(x,H-y-h,w,h);C.clipPath(p,stroke=0)
    r=w/(d-a);C.drawImage(str(path),x-a*r,H-y-(ih/ref-b)*r,iw/ref*r,ih/ref*r);C.restoreState()
def dot(x,y,c=A): ink(c);C.circle(x,H-y,2.4,stroke=0,fill=1)
def quote(y,s,by):
    line(44,y,436,y,rule);mid(y+41,s,'I',23,fg);mid(y+72,by,'B',12,sub,1)
def row(y,a,b):
    txt(50,y,a,'B',18,fg);txt(430,y,b,'R',17,fg,'r');line(50,y+11,430,y+11,rule)
def cover():
    page(1,True)
    C.saveState()
    p=C.beginPath();p.moveTo(58,124);p.lineTo(58,279);p.curveTo(58,508,422,508,422,279);p.lineTo(422,124);p.close()
    C.clipPath(p,stroke=0);photo('img/nest.jpg',58,254,364,332,.31,.4);C.restoreState()
    C.setLineWidth(1.15);C.setStrokeColor(HexColor(B));C.drawPath(p,fill=0,stroke=1)
    mid(51,'СЕМЕЙНЫЙ АРХИВ','B',12,B,3)
    mid(146,'Скиргайло','B',81,P)
    mid(198,'Как его звали дома?','I',33,B)
    mid(633,'Документальная повесть','R',21,P)
    mid(669,'АНТОГИНЕ    /    МАРЬИНО    /    КИТРЮМ','B',10,B,1.5)
    C.showPage()
cover()
page(2);heading('СЕМЕЙНАЯ БИБЛИОТЕКА     /     2026','Содержание')
items=[(3,'Пролог. Как его звали дома?'),(4,'I. Три буквы'),(8,'II. Деревня, которой не было'),(12,'III. Муж Элеоноры'),(15,'IV. Девятнадцатое декабря'),(18,'V. Мягкий знак'),(20,'VI. Вернулся в сентябре'),(24,'Две ветви за одним столом'),(25,'Эпилог. Когда закроют книгу'),(26,'Архив и семейные источники')]
for j,(num,t) in enumerate(items):
    y=154+j*41
    txt(44,y,t,'B',19,G);txt(435,y,'%02d'%num,'B',17,A,'r');line(44,y+12,436,y+12)
    C.linkRect('', 'p'+str(num),(41,H-y-12,440,H-y+24),thickness=0)
prose('По материалам Валерии Чирковой и воспоминаниям Ирины Скиргайло. Даты приведены по записям. Семейные версии отмечены в рассказе.',582,640,z=16,f='I',c=M)
C.showPage()
def families():
    mid(242,'Казимир Скиргайло  и  Элеонора Синкевич','B',20,P)
    line(240,255,240,279,B);line(85,279,393,279,B)
    for i,(name,year) in enumerate([('Анна','1829'),('Паулина','1832'),('Антон','1834'),('Матеуш','1837')]):
        x=[85,188,291,393][i];line(x,279,x,300,B);dot(x,300,B)
        txt(x,326,name,'B',18,P,'c');txt(x,349,year,'R',16,B,'c')
    line(291,363,291,381,B);line(291,381,240,381,B);line(240,381,240,398,B)
    mid(425,'Антон  и  Францишка Петрусевич','B',21,P)
    line(240,439,240,462,B);line(85,462,393,462,B)
    for i,(name,year) in enumerate([('Осип','1861'),('Антоний','1862'),('Казимира','1863'),('Игнатий¹','1874')]):
        x=[85,188,291,393][i];line(x,462,x,481,B);dot(x,481,B)
        txt(x,506,name,'B',18,P,'c');txt(x,529,year,'R',16,B,'c')
    prose('¹ В 1874 году записана только мать. В записях о смерти Антона и Францишки Игнатий назван их сыном.',587,636,z=15,c=B,f='I')
def joined():
    for x,col in [(137,['Осип Осипович','Владимир Осипович','Валерий Скиргайло']),(343,['Пётр и Екатерина','Нина Петровна','Ирина Старчикова'])]:
        for j,v in enumerate(col):
            y=258+j*89;txt(x,y,v,'B',18,P,'c')
            if j<2:line(x,y+13,x,y+60,B);dot(x,y+60,B)
        line(x,452,x,481,B)
    line(137,481,343,481,B);line(240,481,240,512,B);dot(240,512,B)
    mid(550,'Валерия','I',37,P)
    mid(600,'Фрагмент древа по семейным сведениям','I',16,B)
chap=json.loads(Path('tools/chapters.json').read_text())
for i,(k,t,s,kind) in enumerate(chap,3):
    page(i,kind in ('family','join','end','scan'))
    heading(k,t)
    if kind in ('text','end'):
        yy=prose(s,152,614,z=19.5)
        if yy<616:mark(240,(yy+640)/2,.55,sub)
    elif kind=='strip':
        prose(s,147,424)
        detail('img/first/1699.jpg',1,(93,2390,1794,2660),0,466,480)
        mid(575,'Antoginie  ·  8  ·  Eva','I',26,G)
        mid(610,'Фрагмент записи о крещении','B',13,A,1)
    elif kind=='scan':
        photo('img/first/1699.jpg',110,127,260,473)
        line(72,490,104,490,B,1.3);dot(104,490,B)
        txt(43,494,'08','B',15,B)
        for j,l in enumerate(s.split('\n')):mid(621+j*17,l,'R',13,P)
    elif kind in ('nest','babtai'):
        path='img/nest.jpg' if kind=='nest' else D/'babtai.jpg'
        photo(path,0,129,480,239,.5,.36)
        txt(44,390,'Вандзёгала, 2009    /    Arvydas75' if kind=='nest' else 'Бобты, 2008    /    Tomas Čekanavičius','I',14,M)
        prose(s,428,z=17.6)
    elif kind in ('kazan','kama'):
        hh=305 if kind=='kazan' else 297
        photo(D/(kind+'.jpg'),0,126,480,hh,.5,.13)
        txt(44,149+hh,'Казанский кремль  ·  Старая открытка' if kind=='kazan' else 'Кама у Сарапула, 2008    /    Bernt Rostad','I',14,M)
        prose(s,174+hh,639,z=17.5)
    elif kind=='family':
        prose(s,147,200,z=16.5);families()
    elif kind=='join':
        prose(s,147,209,z=17);joined()
    elif kind=='seven':
        prose(s,146,369,z=17.6)
        for j,(a,b) in enumerate([('Маврикий Матеуш','1851'),('Анна','1853'),('Антоний','1855'),('Зофья','1857'),('Ипполит','1861–1865'),('Павлина','1863–1865'),('Альбина','1866')]):row(403+j*35,a,b)
    elif kind=='volumes':
        for j,box in enumerate([(315,372,544,418),(300,159,527,213)],1):
            y=143+(j-1)*131
            detail(D/('volume%d.jpg'%j),Image.open(D/('volume%d.jpg'%j)).size[0]/1150,box,64,y,352)
            mid(y+99,['Том I    /    Страница 304    /    № 7690','Том II    /    Страница 286    /    № 17067'][j-1],'B',13,A,.5)
        prose(s,423,z=18)
    elif kind=='army':
        prose(s,148,417)
        for j,(a,b) in enumerate([('14 апреля 1944','Приказ № 181'),('6 октября 1944','Приказ № 38/н'),('22 декабря 1944','Госпиталь № 1766')]):row(463+j*48,a,b)
        mid(617,'Из наградных и медицинских документов ЦАМО','I',15,M)
    elif kind=='note':
        prose(s,148,405)
        rect(0,430,480,125,G)
        mid(483,'«Бабушка Екатерина Алекс. —','I',25,P);mid(516,'родная сестра бабушки Ираиды».','I',25,P)
        prose('Так в древе появилась Екатерина Постникова. Её собственную метрику за 1915 год ещё ищут.',592,638,z=16,f='I')
    C.showPage()
def ref(y,title,details,url=None):
    txt(44,y,title,'B',18,G)
    if url:
        txt(436,y,'открыть','I',14,A,'r')
        C.linkURL(url,(40,H-y-8,439,H-y+18),relative=0,thickness=0)
    prose(details,y+22,y+70,z=15.4,c=M,lead=1.16)
    line(44,y+78,436,y+78)
page(26);heading('ИСТОЧНИКИ     /     I','Книги приходов')
ep='https://www.epaveldas.lt/preview?id='
ref(149,'Ева и два Яна','Вендзягола. Литовский государственный исторический архив (LVIA), ф. 1349, оп. 1, д. 11. Кадры 6, 46, 311. Крещения 1699 и 1718 годов, смерть ребёнка в 1720 году.',ep+'1349/1/11')
ref(246,'Дети Элеоноры','Бобты. LVIA, ф. 1347, оп. 1, д. 15. Кадры 26, 44, 64, 85. Элеонора на чужих крестинах — кадры 14 и 46. В записях встречаются разные формы её имени.',ep+'1347/1/15')
ref(343,'Две свадьбы','Вендзягола. LVIA, ф. 1349, оп. 1, д. 29. Паулина и Августин — кадр 16, № 7. Антон и Францишка — кадр 97, № 14. Семья Урбановичей — ф. 1347, оп. 1, дела 17, 18 и 1.',ep+'1349/1/29')
ref(440,'Крещение Осипа','Бобты. LVIA, ф. 1347, оп. 1, д. 1, кадр 63, № 10. Даты рождения и крещения — 16 и 17 января 1861 года. Игнатий — д. 7, кадр 163, № 35.',ep+'1347/1/1')
ref(537,'Поимённые списки детей','Бобты. LVIA, ф. 1347, оп. 1. Смерть Антона — д. 11, кадр 146, № 29. Смерть Францишки Мингайло — д. 14, кадр 8, № 74. Возраст в поздних записях расходится с метриками.',ep+'1347/1/14')
C.showPage()
page(27);heading('ИСТОЧНИКИ     /     II','Свидетельства')
ar='https://archive.org/details/russianempirecertificatesofconviction1903volume'
ref(145,'Марьино и Высокая Гора','Ф. З. Лящин, краеведческие заметки о Марьине на сайте «НашиПредки». Связь между двумя Осипами в семейной схеме требует метрической записи.', 'https://nashipredki.com/member/42959')
ref(241,'Осип Антонов и Зиновия Григорьева','«Ведомость справок о судимости», 1903. Том 1, с. 304, № 7690. Том 2, с. 286, № 17067. Уложение о наказаниях, редакция 1885 года, статьи 1554 и 1555.',ar+'1/page/n152')
C.linkURL(ar+'2/page/n143',(42,H-313,438,H-244),relative=0,thickness=0)
ref(337,'Осип Осипович Скиргайло','ЦАМО, ф. 33, оп. 686196, д. 2133, скан 321. Наградная картотека, шкаф 80, ящик 1. Карточка госпиталя № 1766 в базе «Память народа».','https://pamyat-naroda.ru/heroes/podvig-chelovek_nagrazhdenie45797494/')
ref(433,'Пётр Мартьянович Масленников','ЦАМО, ф. 33, оп. 690155, д. 5626 и оп. 686196, д. 636. Сопоставление с семейной историей основано на совпадении имени, профессии, времени и места призыва.','https://pamyat-naroda.ru/heroes/person-hero77027034/')
ref(529,'Семейное собрание','Тетрадь родословных записей, повторное свидетельство о рождении Ираиды Постниковой от 5 октября 1949 года. Воспоминания Ирины Скиргайло и журнал поисков за октябрь — декабрь 2026 года.')
C.showPage()
page(28,True)
mark(240,110,1.3,B);mid(216,'Скиргайло','B',54,P)
mid(267,'Как его звали дома?','I',26,B)
line(163,316,317,316,B)
mid(384,'ФОТОГРАФИИ','B',11,B,2)
for j,(cap,url) in enumerate([('Вандзёгала  ·  Arvydas75, 2009  ·  Public domain','Vandziogalos_baznycia.JPG'),('Бобты  ·  Tomas Čekanavičius, 2008  ·  Attribution','Babtu_Sv._apastalu_Petro_ir_Povilo_baznycia.jpg')]):
    y=423+j*25;mid(y,cap,'R',15,P)
    C.linkURL('https://commons.wikimedia.org/wiki/File:'+url,(45,H-y-6,435,H-y+16),relative=0,thickness=0)
mid(473,'Казанский кремль  ·  Старая открытка  ·  Public domain','R',15,P)
C.linkURL('https://commons.wikimedia.org/wiki/File:Kazan_blagoveshenski_kreml.jpg',(44,H-478,436,H-455),thickness=0)
mid(498,'Approaching the Kama  ·  Bernt Rostad, 2008  ·  CC BY 2.0','R',15,P)
C.linkURL('https://commons.wikimedia.org/wiki/File:Approaching_the_Kama.jpg',(44,H-504,363,H-482),thickness=0)
C.linkURL('https://creativecommons.org/licenses/by/2.0/',(363,H-504,440,H-482),thickness=0)
mid(523,'Wikimedia Commons. Снимки кадрированы.','I',15,P)
mid(557,'Схемы составлены по семейному древу.','R',15,P)
mid(579,'Факсимиле — ePaveldas и Internet Archive.','R',15,P)
mid(639,'СЕМЕЙНОЕ ИЗДАНИЕ    /    2026','B',11,B,1.6)
C.showPage();C.save()
pdf=fitz.open(D/'Skirgailo.pdf')
assert len(pdf)==28
sheet=Image.new('RGB',(5*210,6*305),'#b2b1ab')
for ix,p in enumerate(pdf):
    assert len(p.get_text())>40
    assert '\ufffd' not in p.get_text()
    pic=p.get_pixmap(matrix=fitz.Matrix(.42,.42))
    sheet.paste(Image.frombytes('RGB',(pic.width,pic.height),pic.samples),(ix%5*210,ix//5*305))
    if ix+1 in [1,4,5,11,16,17,20,23,24,27,28]:
        p.get_pixmap(matrix=fitz.Matrix(1.25,1.25)).save(str(D/f'page{ix+1}.jpg'))
sheet.save(D/'pages.jpg',quality=90)
print('pages:',len(pdf),'links',sum(len(p.get_links()) for p in pdf))
