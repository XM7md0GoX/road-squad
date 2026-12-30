# many cold starts, right after installing, after resizing the screen, after a visit home: does the first picture always come, and how often was the 3D drawing refused at first?
import sys
src=open('test/phone.py').read();src=src[:src.index("try:main()")];exec(src)
ASK="""(async()=>{const c=document.getElementById('gl');let n=0,on=true;const q=()=>{n++;if(on)requestAnimationFrame(q)};requestAnimationFrame(q);await new Promise(r=>setTimeout(r,2000));on=false;
let same='-',fresh='-';try{const g=c.getContext('webgl2');same=g?'ok'+(g.isContextLost()?' lost':'')+' '+g.drawingBufferWidth+'x'+g.drawingBufferHeight:'null'}catch(e){same=''+e}try{const g=document.createElement('canvas').getContext('webgl2');fresh=g?'ok'+(g.isContextLost()?' lost':''):'null'}catch(e){fresh=''+e}
return JSON.stringify({beats:n,hidden:document.hidden,focus:document.hasFocus(),canvas:c.width+'x'+c.height+' '+c.style.visibility,game:!!self.game,mode:self.game&&game.mode,sub:document.getElementById('sub').textContent.slice(0,60),off:document.getElementById('go').disabled,same,fresh,clarity:self.game&&game.clarity,page:self.ROADV})})()"""
online(False);bad=0;N=30;R=[]
sh('settings put system font_scale 1.3')
for k in range(N):
    way=['new install','screen resized','home, then killed'][k%3]
    if way=='new install':
        adb('uninstall',PKG);adb('install','test/final.apk')
        if k%2:sh('settings delete secure immersive_mode_confirmations')
    if way=='screen resized':
        if k%2:small()
        else:sh('wm size reset');sh('wm density reset');time.sleep(2)
    sh('logcat -c');t=time.time();launch()
    try:p=Page()
    except Exception as e:say('no page',e);bad+=1;continue
    fine=p.until(READY,16);s=time.time()-t;a=p.js("self.game&&game.clarity.asks");R.append((round(s,1),a))
    if fine:say(f'start {k+1:2d} {way:18s}: first picture after about {s:4.1f} s, refused {a} times')
    else:
        bad+=1;say(f'start {k+1:2d} {way:18s}: NO PICTURE after {s:4.1f} s',p.js(ASK));shot(f'stuck-{k+1}');say('   engine messages:',sh("logcat -d -v time | grep -iE 'chromium|webgl|gpu' | grep -viE 'VariationsUtils|HTTP Cache|Fenced|Topics|SharedStorage|variations_seed|dns_config|NullHyp|audio_lat' | cut -c1-220 | tail -14"));say('   and later:',p.until(READY,45),p.js("JSON.stringify([self.ROADV,self.game&&game.clarity])"))
    if p.errs:say('   page errors',p.errs[:4])
    try:p.w.close()
    except Exception:pass
    if way=='screen resized':sh('input keyevent 3');time.sleep(9)
    sh('am force-stop',PKG);time.sleep(1)
say(N-bad,'of',N,'starts fine; refused at first:',[r for r in R if r[1]])
