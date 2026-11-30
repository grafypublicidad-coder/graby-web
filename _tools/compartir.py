"""Genera la vista previa al compartir de cada producto.
Uso (desde la carpeta del repositorio):  python3 _tools/compartir.py
Lee ITEMS de index.html y crea:
  img/og/<id>.jpg   imagen 1200x630 con foto, nombre y precio
  p/<id>/index.html página con las etiquetas Open Graph que redirige a /#p-<id>
Volver a correrlo cada vez que se agrega un producto o cambia un precio."""
import re, os, html, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F=os.path.join(ROOT,'_tools','fonts')
SITE='https://graby.online/'
AZ=(47,44,180);NO=(19,18,54);HU=(244,240,231);CO=(217,112,43);LA=(156,154,244)
def font(n,s):return ImageFont.truetype(os.path.join(F,n),s)
def js_str(v):return json.loads('"'+v.replace("\\'","'").replace('"','\\"')+'"')
def items():
    s=open(os.path.join(ROOT,'index.html'),encoding='utf-8').read()
    i=s.index('var ITEMS');j=s.index('];',i);out=[]
    for part in s[i:j].split("{i:'")[1:]:
        iid=part[:part.index("'")];body=part
        g=lambda k:(re.search(r"\b"+k+r":'((?:[^'\\]|\\.)*)'",body) or [None,''])[1]
        out.append(dict(i=iid,t=js_str(g('t')),d=js_str(g('d')),p=js_str(g('p')),k=js_str(g('k'))))
    return out
def wrap(d,txt,f,w):
    lines=[];cur=''
    for wd in txt.split():
        t=(cur+' '+wd).strip()
        if d.textlength(t,font=f)<=w or not cur:cur=t
        else:lines.append(cur);cur=wd
    return lines+[cur]
def g_logo(d,x,y,S,col):
    # G de un trazo: arco + barra, y punto cobre (viewBox 40)
    lw=max(2,int(3.4*S));r=14*S;cx,cy=x+20*S,y+20*S
    d.arc((cx-r,cy-r,cx+r,cy+r),start=-32.6+0,end=360-40.4+5,fill=col,width=lw)
    d.line((cx+14*S,cy,cx+1.4*S,cy),fill=col,width=lw)
    d.ellipse((x+33.3*S-2.2*S,y+15.7*S-2.2*S,x+33.3*S+2.2*S,y+15.7*S+2.2*S),fill=CO)
def card(it):
    W,H=1200,630;im=Image.new('RGB',(W,H),NO);d=ImageDraw.Draw(im)
    ph=Image.open(os.path.join(ROOT,'img',it['i']+'.jpg')).convert('RGB')
    s=max(H/ph.width,H/ph.height);ph=ph.resize((round(ph.width*s),round(ph.height*s)),Image.LANCZOS)
    ph=ph.crop(((ph.width-H)//2,(ph.height-H)//2,(ph.width-H)//2+H,(ph.height-H)//2+H));im.paste(ph,(W-H,0))
    x0,tw=56,W-H-56-48
    fm=font('SM700.ttf',19);lab=('GRABY · '+it['k'].replace('·','/')).upper()
    d.rectangle((x0,74,x0+30,77),fill=CO);d.text((x0+44,76),lab,font=fm,fill=LA,anchor='lm')
    for sz in range(64,30,-2):
        ft=font('IT900i.ttf',sz);L=wrap(d,it['t'],ft,tw)
        if len(L)<=3:break
    y=128
    for ln in L:d.text((x0,y),ln,font=ft,fill=HU);y+=int(sz*1.06)
    fp=font('IT600.ttf',24);dl=wrap(d,it['d'],fp,tw)[:3]
    if len(wrap(d,it['d'],fp,tw))>3:dl[-1]=dl[-1].rstrip('.,')+'…'
    y+=18
    for ln in dl:d.text((x0,y),ln,font=fp,fill=(200,199,232));y+=34
    fpr=font('IT900i.ttf',36);pt=it['p'];pw=d.textlength(pt,font=fpr)
    if pw>tw-40:fpr=font('IT900i.ttf',28);pw=d.textlength(pt,font=fpr)
    by=H-170;d.rounded_rectangle((x0,by,x0+pw+48,by+64),32,fill=HU);d.text((x0+24,by+33),pt,font=fpr,fill=NO,anchor='lm')
    g_logo(d,x0,H-82,1.05,HU);d.text((x0+56,H-61),'graby.online',font=font('SM700.ttf',22),fill=HU,anchor='lm')
    os.makedirs(os.path.join(ROOT,'img','og'),exist_ok=True);im.save(os.path.join(ROOT,'img','og',it['i']+'.jpg'),quality=86,optimize=True)
ICON=''
def page(it):
    e=html.escape;t=it['t']+' · Graby';desc=it['d']+' '+it['p']+'.';url=SITE+'p/'+it['i']+'/';img=SITE+'img/og/'+it['i']+'.jpg'
    doc=f'''<!doctype html>
<html lang="es-AR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="Graby">
<meta property="og:locale" content="es_AR">
<meta property="og:title" content="{e(it['t'])} · {e(it['p'])}">
<meta property="og:description" content="{e(it['d'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:secure_url" content="{img}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(it['t'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(it['t'])} · {e(it['p'])}">
<meta name="twitter:description" content="{e(it['d'])}">
<meta name="twitter:image" content="{img}">
{ICON}
<script>location.replace('/#p-{it['i']}')</script>
<style>body{{margin:0;font:16px system-ui;background:#131236;color:#F4F0E7;display:grid;place-items:center;min-height:100vh;text-align:center}}a{{color:#9C9AF4}}</style>
</head><body><p>{e(it['t'])}<br><a href="/#p-{it['i']}">Ver el producto en graby.online</a></p></body></html>
'''
    os.makedirs(os.path.join(ROOT,'p',it['i']),exist_ok=True);open(os.path.join(ROOT,'p',it['i'],'index.html'),'w',encoding='utf-8').write(doc)
if __name__=='__main__':
    _s=open(os.path.join(ROOT,'index.html'),encoding='utf-8').read();ICON=re.search(r'<link rel="icon"[^>]*>',_s).group(0)
    its=items()
    for it in its:card(it);page(it)
    print(len(its),'productos')
