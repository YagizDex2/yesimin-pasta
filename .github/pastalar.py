# Drive klasöründeki yeni pasta fotoğraflarını siteye ekler, klasörden silineni siteden kaldırır.
import html,io,json,os,re,sys,time,urllib.request
from pathlib import Path
from PIL import Image,ImageOps
K=os.environ.get('KLASOR','').strip()
if not K:print('Klasor bagli degil');sys.exit(0)
Y=Path('y');Y.mkdir(exist_ok=True);LJ=Y/'liste.json'
def al(u):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60) as r:return r.read()
        except Exception as e:
            h=type(e).__name__;time.sleep(4)
    raise RuntimeError(h)
try:s=al(f'https://drive.google.com/embeddedfolderview?id={K}').decode('utf8','replace')
except RuntimeError as e:sys.exit(f'Klasor acilmadi: {e}')
if 'flip-entries' not in s and 'flip-list' not in s:sys.exit('Klasor okunamadi, site oldugu gibi kaldi')
eski={x['id']:x for x in json.loads(LJ.read_text('utf8'))} if LJ.exists() else {}
def laf(ad):
    ad=re.sub(r'\.\w{2,5}$','',ad).strip()
    # telefonun verdiği adlar yazı sayılmaz
    if re.match(r'(img|dsc|pxl|screenshot|ekran görüntüsü|whatsapp|received|signal|fb_)[\W_\d]',ad+' ',re.I) or re.fullmatch(r'(image|photo|foto|fotoğraf|resim|kopya)[\W_\d]*',ad,re.I) or len(re.findall(r'[a-zçğıöşü]',ad,re.I))<3 or re.fullmatch(r'[0-9a-f-]{16,}',ad,re.I):return ''
    return re.sub(r'\s+',' ',ad.replace('_',' '))[:40]
yeni=[]
for p in s.split('<div class="flip-entry" id="entry-')[1:]:
    i=re.match(r'[\w-]+',p).group();t=re.search(r'/type/(\w+)/',p);ad=re.search(r'flip-entry-title">(.*?)</div>',p,re.S)
    if not t or t.group(1)!='image':continue
    ad=laf(html.unescape(ad.group(1)) if ad else '')
    if i in eski and (Y/f'{i}.webp').exists():yeni.append({**eski[i],'ad':ad});continue
    try:
        im=ImageOps.exif_transpose(Image.open(io.BytesIO(al(f'https://drive.google.com/thumbnail?id={i}&sz=w1600')))).convert('RGB')
        ImageOps.fit(im,(720,900),Image.LANCZOS).save(Y/f'{i}.webp',quality=82,exif=b'')
        yeni.append({'id':i,'ad':ad,'t':int(time.time())})
    except Exception as e:print('atlandi:',type(e).__name__)
yeni.sort(key=lambda x:-x['t']);yeni=yeni[:40];var={x['id'] for x in yeni}
for f in Y.glob('*.webp'):
    if f.stem not in var:f.unlink()
LJ.write_text(json.dumps(yeni,ensure_ascii=False,indent=1),'utf8');print(len(yeni),'fotograf')
