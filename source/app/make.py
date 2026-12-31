# builds the Android app, and the files it updates itself from; see README.md
import sys,os,io,re,json,base64,datetime
from fontTools.ttLib import TTFont
from cryptography import x509;from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes;from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12,BestAvailableEncryption
from app import classes_dex;from res import *;from pack import signed
PKG='com.roadsquad.game';KEY,PASS=os.environ.get('ROADSQUAD_KEY','roadsquad-signing-key.p12'),os.environ.get('ROADSQUAD_PASS','').encode()
HERE=os.path.dirname(os.path.abspath(__file__));near=lambda f:open(os.path.join(HERE,f),encoding='utf8').read()
def lettering(): # Lilita One, unchanged, only packed as WOFF, so it is there without internet
    f=TTFont(os.path.join(HERE,'LilitaOne-Regular.ttf'),recalcBBoxes=False,recalcTimestamp=False);f.flavor='woff';o=io.BytesIO();f.save(o)
    return '<style>/* Lilita One, Copyright (c) 2011 Juan Montoreano, with Reserved Font Name Lilita. SIL Open Font License 1.1, https://openfontlicense.org */\n@font-face{font-family:"Lilita One";font-display:block;src:url(data:font/woff;base64,'+base64.b64encode(o.getvalue()).decode()+') format("woff")}</style>'+arabic()
def arabic(): # Lalezar, only its Arabic letters
    from fontTools import subset
    o=subset.Options();o.layout_features=['init','medi','fina','isol','rlig','liga','calt','ccmp','locl','mark','mkmk','kern'];o.hinting=False;o.glyph_names=False;o.notdef_outline=True;o.name_IDs=[0,1,2,3,4,5,6,13,14];o.recalc_timestamp=False
    f=subset.load_font(os.path.join(HERE,'Lalezar-Regular.ttf'),o);s=subset.Subsetter(o);s.populate(unicodes=range(0x600,0x700));s.subset(f);f.flavor='woff';b=io.BytesIO();f.save(b)
    return '\n<style>/* Lalezar, Copyright 2015 The Lalezar Project Authors (https://github.com/BornaIz/Lalezar), Arabic letters only. SIL Open Font License 1.1, https://openfontlicense.org */\n@font-face{font-family:"Lalezar";font-display:block;src:url(data:font/woff;base64,'+base64.b64encode(b.getvalue()).decode()+') format("woff")}</style>'
def mark(t): # the same fingerprint as in updates.js
    u=t.encode('utf-16-le');M=0xffffffff;im=lambda x,y:x*y&M;x,y=0xdeadbeef,0x41c6ce57
    for i in range(0,len(u),2):c=u[i]|u[i+1]<<8;x=im(x^c,2654435761);y=im(y^c,1597334677)
    x=im(x^x>>16,2246822507)^im(y^y>>13,3266489909);y=im(y^y>>16,2246822507)^im(x^x>>13,3266489909);d='0123456789abcdefghijklmnopqrstuvwxyz'
    def b36(n):
        o=''
        while n:n,k=divmod(n,36);o=d[k]+o
        return o or '0'
    return b36(y)+'-'+b36(x)
def page(src,v,where=None):
    s=open(src,encoding='utf8').read()
    def r(a,b):
        nonlocal s;assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
    r('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lilita+One&family=Lalezar&display=swap">',f"<script>self.ROADAPP=1;self.ROADV={v};try{{const t=JSON.parse(localStorage.getItem('roadsquad-app')).top;if(t>0)document.documentElement.style.setProperty('--sa',t/devicePixelRatio+'px')}}catch(e){{}}"+(f';self.ROADSRC="{where}"' if where else '')+'</script>\n'+lettering())
    s=re.sub(r'<meta name="claude:search"[^>]*>\n','',s,count=1)
    r('initial-scale=1,user-scalable=no"','initial-scale=1,user-scalable=no,viewport-fit=cover"')
    r('<button id="mvl">Load</button></div>`)]};','<button id="mvl">Load</button></div>`)+ROADNOTE()]};')
    r('self.game={fitAll,','self.game={note2,fitAll,')
    js=s[s.rindex('<script>'):];names=re.findall(r'^(?:async )?function\s+([\w$]+)',js,re.M);double={n for n in names if names.count(n)>1};assert not double,('declared twice, the second would silently replace the first',double)
    i=s.rindex('<script>');s=s[:i]+'<script>\n'+near('updates.js')+'</script>\n'+s[i:] # before the game, so updates still arrive if the game itself can't start
    i=s.rindex('</script>')+9 # a full-screen window isn't resized for the keyboard, so the box being typed in moves to the upper part
    return s[:i]+EDGES+"""\n<script>{const E=document.getElementById('sheet');E.addEventListener('focusin',e=>{const t=e.target;if(!t.matches('input,textarea'))return;E.style.paddingBottom='70vh';setTimeout(()=>{if(t.isConnected)E.scrollTop+=t.getBoundingClientRect().top-innerHeight*.24},60)});new MutationObserver(()=>{if(E.hidden)E.style.paddingBottom=''}).observe(E,{attributes:true,attributeFilter:['hidden']})}</script>"""+s[i:]
def boot(v,shell):return '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no,viewport-fit=cover"><title>Road squad</title><style>html,body{margin:0;height:100%;background:#2f9fe8}p{color:#fff;font:20px/1.5 sans-serif;margin:0;padding:30vh 28px 0;text-align:center}</style></head><body><script>\n'+near('boot.js').replace('0/*built*/',str(v)).replace('0/*shell*/',str(shell))+'</script></body></html>\n'
# the app fills the whole screen: buttons keep clear of the camera hole at the top, the sky goes behind it
EDGES="""
<style>
:root{--st:max(env(safe-area-inset-top,0px),var(--sa,0px));--sb:env(safe-area-inset-bottom,0px)}
#hud{padding-top:calc(12px + var(--st))}
#perks{top:calc(134px + var(--st));max-height:calc(100% - 236px - var(--st) - var(--sb))}
#toast{top:calc(68px + var(--st))}
#next,#spd{top:calc(64px + var(--st))}
#gun,#abil{bottom:calc(22px + var(--sb))}
#menu{padding-top:calc((76px + var(--st))/var(--k,1));padding-bottom:calc(20px + var(--sb))}
@media(max-height:700px){#menu{padding-top:calc((66px + var(--st))/var(--k,1));padding-bottom:calc(10px + var(--sb))}}
#pick{padding-top:calc(70px + var(--st))}
#duel,#loot{padding-top:calc(20px + var(--st));padding-bottom:calc(20px + var(--sb))}
#sheet{padding-top:calc(16px + var(--st));padding-bottom:calc(28px + var(--sb))}
#sheet header{top:calc(-16px - var(--st));margin-top:calc(-16px - var(--st));padding-top:calc(14px + var(--st))}
</style>"""
def identity():
    if not os.path.exists(KEY):
        if '--new-key' not in sys.argv:sys.exit('The signing key is missing: '+KEY+'. Without the same key, an update cannot install over the app.')
        k=rsa.generate_private_key(public_exponent=65537,key_size=2048);n=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'Road squad')]);t=datetime.datetime(2026,12,1)
        c=x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(k.public_key()).serial_number(x509.random_serial_number()).not_valid_before(t).not_valid_after(t.replace(year=2076)).sign(k,hashes.SHA256())
        open(KEY,'wb').write(pkcs12.serialize_key_and_certificates(b'roadsquad',k,c,None,BestAvailableEncryption(PASS)))
    k,c,_=pkcs12.load_key_and_certificates(open(KEY,'rb').read(),PASS);return k,c
def manifest(code,name):
    A='android.';cfg=4|8|0x10|0x20|0x40|0x80|0x100|0x200|0x400|0x800|0x1000|0x2000|0x4000|0x10000000|0x40000000 # every change the page handles by itself, so a run is never restarted
    return axml(('manifest',{':package':(TEXT,PKG),'versionCode':(DEC,code),'versionName':(TEXT,name)},[
     ('uses-sdk',{'minSdkVersion':(DEC,24),'targetSdkVersion':(DEC,35)},[]),
     ('uses-permission',{'name':(TEXT,A+'permission.INTERNET')},[]),('uses-permission',{'name':(TEXT,A+'permission.VIBRATE')},[]),
     ('uses-feature',{'glEsVersion':(HEX,0x30000),'required':(BOOL,True)},[]),
     ('application',{'theme':(REF,0x0103000a),'label':(TEXT,'Road squad'),'icon':(REF,0x7f010000),'allowBackup':(BOOL,True),'hardwareAccelerated':(BOOL,True)},[
      ('activity',{'name':(TEXT,PKG+'.Main'),'exported':(BOOL,True),'launchMode':(DEC,2),'screenOrientation':(DEC,1),'configChanges':(HEX,cfg)},[
       ('intent-filter',{},[('action',{'name':(TEXT,A+'intent.action.MAIN')},[]),('category',{'name':(TEXT,A+'intent.category.LAUNCHER')},[])])])])]))
def main(src,v,code,name,out,where=None):
    rd=lambda f:open(os.path.join(HERE,f),'rb').read()
    icon=axml(('adaptive-icon',{},[('background',{'drawable':(REF,0x7f010001)},[]),('foreground',{'drawable':(REF,0x7f010002)},[])]))
    arsc=table(PKG,'mipmap',['ic','ic_back','ic_front'],[(config(640),{'ic':'res/ic.png','ic_back':'res/ic_back.png','ic_front':'res/ic_front.png'}),(config(0xfffe,26),{'ic':'res/ic.xml'})])
    files=[('AndroidManifest.xml',manifest(code,name),1),('classes.dex',classes_dex(),1),('resources.arsc',arsc,0),('res/ic.xml',icon,1),('res/ic.png',rd('ic.png'),0),('res/ic_back.png',rd('bg.png'),0),('res/ic_front.png',rd('fg.png'),0),('assets/index.html',boot(v,code).encode(),1),('assets/game.html',page(src,v,where).encode(),1)]
    a=signed(files,*identity());open(out,'wb').write(a);print(out,len(a),'bytes')
def release(src,v,note,repo,shell=0): # what the app downloads
    assert len(note)<=160,'the note is cut after 160 letters'
    t=page(src,v);open(os.path.join(repo,'game.html'),'w',encoding='utf8',newline='\n').write(t);json.dump({'v':v,'n':len(t.encode('utf-16-le'))//2,'h':mark(t),'shell':shell,'note':note,'apk':'https://github.com/XM7md0GoX/road-squad/raw/main/Road-squad.apk'},open(os.path.join(repo,'version.json'),'w'),indent=1);print('version',v,'written to',repo,len(t))
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='--new-key']
    if a[0]=='app':main(a[1],int(a[2]),int(a[3]),a[4],a[5]) # app <link page> <game version> <app number, always one higher> <app name> <file.apk>
    elif a[0]=='release':release(a[1],int(a[2]),a[3],a[4],int(a[5]) if len(a)>5 else 0) # release <link page> <game version, always one higher> <what is new> <repo folder> [lowest app number]
    elif a[0]=='page':open(a[3],'w',encoding='utf8',newline='\n').write(page(a[1],int(a[2]),a[4] if len(a)>4 else None))
