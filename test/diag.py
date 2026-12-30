# is the new version slower? the old and the new page take turns on the same phone, without internet so nothing updates in between
import sys
src=open('test/phone.py').read();src=src[:src.index("try:main()")];exec(src)
FPS="new Promise(r=>{let n=0,t=performance.now();const q=()=>{n++;performance.now()-t<%d?requestAnimationFrame(q):r(+(n/((performance.now()-t)/1000)).toFixed(2))};q()})"
SPY="""(()=>{const g=document.getElementById('gl').getContext('webgl2');if(g.__spy)return;g.__spy=1;self.__rp=[0,0];const f=g.readPixels;g.readPixels=function(...a){const t=performance.now();f.apply(g,a);__rp[0]++;__rp[1]+=performance.now()-t}})()"""
sh('settings put secure immersive_mode_confirmations confirmed');small();online(False);R={}
def go(name,apk,again=False):
    if not again:adb('uninstall',PKG);adb('install',apk)
    sh('am','force-stop',PKG);time.sleep(2);launch();time.sleep(4);p=Page();p.until(READY,60);p.js("(()=>{if(!document.getElementById('duel').hidden)document.getElementById('dn').click();const P=game.P;P.lv=12;P.up=[60,60,40];P.look=null;P.plain='';P.seen={...P.seen,app:1,slime:1,bomber:1,shield:1,bat:1,spitter:1,healer:1};game.menu('menu')})()");time.sleep(4);p.js(SPY)
    a=p.js(FPS%8000);p.js("game.start();game.S.picks=99");time.sleep(1);b=p.js(FPS%12000);say(f'{name:28s} title {a:6.2f}  run {b:6.2f}  step {p.js("game.clarity.level")}  size {p.js("[document.getElementById(`gl`).width,document.getElementById(`gl`).height,devicePixelRatio].join()")}  looks {p.js("__rp.map(v=>Math.round(v)).join()")}  repaired {p.js("game.clarity.sick")}  soldiers {p.js("game.S.n")}  doc {p.js("document.compatMode+[...document.querySelectorAll(`script`)].length")}');R.setdefault(name,[]).append((a,b));p.w.close()
for k in range(2):
    go('version 3 (inside)','test/new.apk');go('version 4 (inside)','test/final.apk')
# and version 4 as a download
adb('uninstall',PKG);adb('install','test/new.apk');online(True);launch();time.sleep(4);p=Page();p.until(READY,60);p.js("(()=>{if(!document.getElementById('duel').hidden)document.getElementById('dn').click()})()");say('downloaded:',p.until("self.ROADV==4&&"+READY,150));time.sleep(12);p.w.close();online(False)
for k in range(2):go('version 4 (downloaded)','',True)
say(R)
