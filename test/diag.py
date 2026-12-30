# what makes version 4 slower in a run? four variants take turns, each with a photo of the screen
import sys
src=open('test/phone.py').read();src=src[:src.index("try:main()")];exec(src)
WRAP="(()=>{if(self.__w)return;self.__w=1;self.__js=0;self.__n=0;const q=requestAnimationFrame;self.requestAnimationFrame=f=>q(t=>{const a=performance.now();f(t);__js+=performance.now()-a;__n++})})()"
FPS="new Promise(r=>{__js=0;__n=0;const t=performance.now();setTimeout(()=>{const d=performance.now()-t;r([+(__n/d*1000).toFixed(2),Math.round(__js/Math.max(1,__n))].join(' /s, js ms '))},%d)})"
LOOK="(()=>{const g=document.getElementById('gl').getContext('webgl2'),q=new Uint8Array(4);game.render();const t=performance.now();g.readPixels(200,600,1,1,g.RGBA,g.UNSIGNED_BYTE,q);return[...q].join('/')+' in '+Math.round(performance.now()-t)+' ms'})()"
sh('settings put secure immersive_mode_confirmations confirmed');small();online(False)
def go(name,apk,look=False):
    adb('uninstall',PKG);adb('install',apk);launch();time.sleep(4);p=Page();p.until(READY,60);p.js(WRAP);p.js("(()=>{if(!document.getElementById('duel').hidden)document.getElementById('dn').click();const P=game.P;P.lv=12;P.up=[60,60,40];P.look=null;P.plain='';P.seen={...P.seen,app:1,slime:1,bomber:1,shield:1,bat:1,spitter:1,healer:1};game.menu('menu')})()");time.sleep(4)
    a=p.js(FPS%6000);x=p.js(LOOK) if look else '';p.js("game.start();game.S.picks=99");time.sleep(1);b=p.js(FPS%10000);shot(name.replace(' ','-'));import glob;from PIL import Image
    f=sorted(glob.glob(f'{OUT}/*{name.replace(" ","-")}.png'))[-1];i=Image.open(f).convert('RGB');w,h=i.size;d=[i.getpixel((int(w*x_),int(h*y))) for x_,y in((.5,.42),(.3,.5),(.7,.5),(.15,.35),(.85,.4))]
    say(f'{name:22s} title {a:22s} run {b:22s} black {sum(sum(q)<9 for q in d)} of 5  repaired {p.js("game.clarity.sick")} plain {p.js("game.clarity.plain")} step {p.js("game.clarity.level")} t {p.js("game.S.t.toFixed(1)")} {x}');p.w.close()
for k in range(3):
    go('version 3','test/new.apk');go('version 3 one look','test/new.apk',True);go('version 4','test/final.apk');go('version 4 no look','test/nolook.apk')
