# how long does the picture stop when a run starts, when the ability is ready and when the cards come up? The game as it was (a.apk) and the new one (b.apk)
import sys
src=open('test/phone.py').read();src=src[:src.index("try:main()")];exec(src)
online(False);sh('settings put secure immersive_mode_confirmations confirmed');sh('wm size 270x585');sh('wm density 110');time.sleep(3)
T={}
def trace(p,name):
    for m,a in(('Tracing.end',{}),):p.call(m,**a)
    end=time.time()+60;h=None
    while time.time()<end and not h:
        r=json.loads(p.w.recv())
        if r.get('method')=='Tracing.tracingComplete':h=r['params'].get('stream')
    if not h:say('no trace');return
    import gzip
    with gzip.open(f'{OUT}/{name}.json.gz','wt') as o:
        while True:
            r=p.call('IO.read',handle=h,size=1000000);o.write(r['data'])
            if r.get('eof'):break
    say('trace',name,os.path.getsize(f'{OUT}/{name}.json.gz'))
def run(which,tr=''):
    sh('am force-stop',PKG);time.sleep(1);launch();time.sleep(2);p=Page()
    if not p.until(READY,60):say('no picture');return
    time.sleep(8)
    if tr:p.call('Tracing.start',traceConfig={'includedCategories':['toplevel','cc','viz','gpu','blink','devtools.timeline','blink.user_timing','skia','android_webview','benchmark']},transferMode='ReturnAsStream')
    if not p.tap('#go',"game.mode=='play'"):say('the tap did not work',p.js("document.getElementById('dt').textContent"));return
    time.sleep(4.5);p.js("(()=>{self.__t1=performance.now();game.S.t=Math.max(game.S.t,game.S.len*.28);document.getElementById('cards').addEventListener('click',()=>self.__t2=performance.now(),true)})()");time.sleep(1.8);ok2=p.tap('#card0',"document.getElementById('pick').hidden");time.sleep(2)
    if tr:trace(p,tr)
    r=json.loads(p.js("JSON.stringify({f:__f,t:[__t0,__t1,self.__t2||0],m:game.mode,l:game.clarity.level,w:game.clarity.drilled})"));t0,t1,t2=r['t']
    def big(a,b):x=[f for f in r['f'] if a<=f[0]<b];return round(max([f[2] for f in x] or [0]))
    typical=sorted(f[2] for f in r['f'] if t0<f[0]<t1);v=(big(t0,t0+1500),big(t0+1500,t1),big(t1,t1+1500),big(t2,t2+1500) if t2 else 0);T.setdefault(which,[]).append(v)
    say(f"{which}: longest gap right after Start {v[0]} ms, until 4.5 s {v[1]}, when the cards come up {v[2]}, after a card is picked {v[3]} | typical {typical[len(typical)//2]:.0f} | level {r['l']} practice {r.get('w')} | first gaps",' '.join(str(round(f[2])) for f in r['f'] if t0<=f[0]<t0+1300))
    if p.errs:say('      errors',p.errs[:3])
    try:p.w.close()
    except Exception:pass
for which in('b','a','b','a'):
    say(which,adb('install','-r','-d','test/'+which+'.apk')[-60:]);launch();time.sleep(9)
    if which=='b' and not T:shot('b');run('b','trace-b')
    for k in range(3):run(which)
for q,v in sorted(T.items()):n=len(v);say({'a':'game as it was','b':'new game'}[q],n,'runs, longest gaps on average: right after Start',round(sum(x[0] for x in v)/n),'| until 4.5 s',round(sum(x[1] for x in v)/n),'| cards come up',round(sum(x[2] for x in v)/n),'| card picked',round(sum(x[3] for x in v)/n))
