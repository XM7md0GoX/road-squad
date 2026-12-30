# starts the app again and again; whenever the first picture is missing, finds out what is stuck
import sys
src=open('test/phone.py').read();src=src[:src.index("try:main()")];exec(src)
ASK="""(async()=>{const c=document.getElementById('gl');let n=0,on=true;const q=()=>{n++;if(on)requestAnimationFrame(q)};requestAnimationFrame(q);await new Promise(r=>setTimeout(r,2000));on=false;
let same='-',fresh='-';try{const g=c.getContext('webgl2');same=g?'ok'+(g.isContextLost()?' lost':'')+' '+g.drawingBufferWidth+'x'+g.drawingBufferHeight:'null'}catch(e){same=''+e}try{const g=document.createElement('canvas').getContext('webgl2');fresh=g?'ok'+(g.isContextLost()?' lost':''):'null'}catch(e){fresh=''+e}
return JSON.stringify({beats:n,hidden:document.hidden,focus:document.hasFocus(),canvas:c.width+'x'+c.height+' '+c.style.visibility,game:!!self.game,mode:self.game&&game.mode,sub:document.getElementById('sub').textContent.slice(0,60),off:document.getElementById('go').disabled,same,fresh,page:self.ROADV,app:localStorage.getItem('roadsquad-app').slice(0,160)})})()"""
sh('settings put secure immersive_mode_confirmations confirmed');adb('uninstall',PKG);say(adb('install','test/final.apk').replace('\n',' '));bad=0;N=16
for k in range(N):
    if k==8:small()
    sh('logcat -c');t=time.time();launch();p=Page();fine=p.until(READY,14);s=time.time()-t
    if fine:say(f'start {k+1:2d}: first picture after about {s:4.1f} s')
    else:
        bad+=1;say(f'start {k+1:2d}: NO PICTURE after {s:4.1f} s',p.js(ASK));shot(f'stuck-{k+1}');say('   engine messages:',sh("logcat -d -v time | grep -iE 'chromium|webgl|gpu' | grep -viE 'VariationsUtils|HTTP Cache|Fenced|Topics|SharedStorage|variations_seed|dns_config|NullHyp|audio_lat' | cut -c1-220 | tail -14"))
        w=p.until(READY,40);say('   and later:',w,p.js("location.href+' '+self.ROADV"))
        if not w:say('   ',p.js(ASK))
    say('   page errors',p.errs[:4]) if p.errs else None
    try:p.w.close()
    except Exception:pass
    if k%2:sh('input keyevent 3');time.sleep(2)
    sh('am force-stop',PKG);time.sleep(2)
say(N-bad,'of',N,'starts fine')
