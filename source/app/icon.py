# the app's picture: the game's red-capped hero with two squad mates on the road
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
BG='''<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f9fe8"/><stop offset=".62" stop-color="#bfe9fb"/></linearGradient><linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8b95a5"/><stop offset="1" stop-color="#5b6473"/></linearGradient></defs>
<rect width="108" height="108" fill="url(#s)"/><rect y="50" width="108" height="58" fill="#46b34a"/><ellipse cx="14" cy="51" rx="24" ry="9" fill="#5cc75f"/><ellipse cx="97" cy="52" rx="26" ry="10" fill="#5cc75f"/>
<path d="M45 50h18l41 58H4z" fill="url(#r)"/><path d="M45 50h2.200L12 108H4z" fill="#fff"/><path d="M63 50h-2.200L96 108h8z" fill="#fff"/><path d="M41 55.700l1.800 0L36 68h-3.500zM29 73.200l3.700 0-8 13.500h-5.200zM67 55.700l-1.800 0L72 68h3.500zM79 73.200l-3.700 0 8 13.500h5.200z" fill="#e8443c"/>
<g fill="#ffd34a"><rect x="51.800" y="22" width="4.400" height="9" rx="2.200"/><rect x="35" y="27" width="3.800" height="8" rx="1.900"/><rect x="69.200" y="27" width="3.800" height="8" rx="1.900"/></g>'''
MATE=lambda x,y,k:f'<g transform="translate({x} {y}) scale({k})"><path d="M6 96c0-30 14-32 36-32s36 2 36 32z" fill="#1f7bf2"/><path d="M4 96c0-26 8-30 18-32v14zM80 96c0-26-8-30-18-32v14z" fill="#1557b0"/><circle cx="42" cy="46" r="21" fill="#f5c299"/><path d="M19 42C17 8 67 8 65 42z" fill="#1f5fd0"/><path d="M16 40h52v6H16z" fill="#174a9f"/><circle cx="35" cy="52" r="3" fill="#212938"/><circle cx="49" cy="52" r="3" fill="#212938"/></g>'
HERO=lambda x,y,k:f'<g transform="translate({x} {y}) scale({k})"><path d="M6 96c0-30 14-32 36-32s36 2 36 32z" fill="#ffb21e"/><path d="M4 96c0-26 8-30 18-32v14zM80 96c0-26-8-30-18-32v14z" fill="#e02b33"/><circle cx="42" cy="46" r="21" fill="#f5c299"/><path d="M33 56q9 7 18 0" fill="none" stroke="#212938" stroke-width="3" stroke-linecap="round"/><path d="M24 32h36l5-17H19z" fill="#e02b33"/><path d="M20 32h44l5 7H15z" fill="#212938"/><circle cx="35" cy="47" r="3.200" fill="#212938"/><circle cx="49" cy="47" r="3.200" fill="#212938"/></g>'
FG=MATE(11.5,38.5,.5)+MATE(54.5,38.5,.5)+HERO(24.6,27.5,.7)
svg=lambda b:f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 108" width="432" height="432">{b}</svg>'
def shoot(p,body,out):
    b=p.chromium.launch();pg=b.new_page(viewport={'width':432,'height':432});pg.set_content(f'<style>*{{margin:0}}body{{background:transparent}}svg{{display:block}}</style>{svg(body)}');pg.screenshot(path=out,omit_background=True);b.close()
with sync_playwright() as p:shoot(p,BG,'bg0.png');shoot(p,FG,'fg0.png')
bg=Image.open('bg0.png').convert('RGB');fg=Image.open('fg0.png').convert('RGBA');bg.save('bg.png',optimize=True);fg.save('fg.png',optimize=True)
full=bg.convert('RGBA');full.alpha_composite(fg);crop=full.crop((72,72,360,360)) # launchers show the middle 72 of 108 units
big=crop.resize((768,768),Image.LANCZOS);m=Image.new('L',(768,768),0);ImageDraw.Draw(m).rounded_rectangle((16,16,751,751),168,fill=255);big.putalpha(m);big.resize((192,192),Image.LANCZOS).save('ic.png',optimize=True)
# how launchers will cut it: circle, rounded square, squircle
show=Image.new('RGB',(1000,300),(236,239,243))
for i,k in enumerate(('circle','round','full')):
    c=(crop if k!='full' else full).resize((260,260),Image.LANCZOS);m=Image.new('L',(1040,1040),0);d=ImageDraw.Draw(m)
    d.ellipse((0,0,1039,1039),fill=255) if k=='circle' else d.rounded_rectangle((0,0,1039,1039),260 if k=='round' else 0,fill=255);show.paste(c.convert('RGB'),(20+i*330,20),m.resize((260,260),Image.LANCZOS))
show.save('icons.png')
