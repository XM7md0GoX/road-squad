# drives the real app on a virtual phone: installs the old app, makes progress, updates it, plays, goes offline, crashes the page's engine
import subprocess,json,time,urllib.request,os,sys,re
import websocket
OUT,API=sys.argv[1],int(sys.argv[2]);PKG='com.roadsquad.game';T0=time.time();score=[0,0]
def sh(*a,t=60):
    try:r=subprocess.run(['adb','shell',*a],capture_output=True,text=True,timeout=t,errors='replace');return(r.stdout+r.stderr).strip()
    except subprocess.TimeoutExpired:return'(no answer)'
def adb(*a,t=180):
    try:r=subprocess.run(['adb',*a],capture_output=True,text=True,timeout=t,errors='replace');return(r.stdout+r.stderr).strip()
    except subprocess.TimeoutExpired:return'(no answer)'
def say(*a):print(f'[{time.time()-T0:5.0f}]',*a,flush=True)
def ok(n,c,x=''):score[not c]+=1;say('PASS' if c else 'FAIL',n,'' if c and x=='' else x);return c
num=[0]
def shot(n):
    num[0]+=1;f=f'{OUT}/{num[0]:02d}-{n}.png'
    with open(f,'wb') as o:subprocess.run(['adb','exec-out','screencap','-p'],stdout=o,timeout=60)
class Page: # the page inside the app, over the same door Chrome's remote inspector uses (open on test phones only)
    def __init__(s,wait=60):
        s.errs=[];s.n=0;end=time.time()+wait;last=''
        while time.time()<end:
            pid=sh('pidof',PKG).split()
            if pid:
                try:
                    adb('forward','--remove-all');adb('forward','tcp:9333',f'localabstract:webview_devtools_remote_{pid[0]}')
                    L=json.load(urllib.request.urlopen('http://127.0.0.1:9333/json/list',timeout=5));u=[x for x in L if x.get('type')=='page'][0]['webSocketDebuggerUrl']
                    s.w=websocket.create_connection(u,timeout=30,suppress_origin=True);s.call('Runtime.enable');s.pid=pid[0];return
                except Exception as e:last=repr(e)
            time.sleep(1)
        raise RuntimeError('no page: '+last+' '+sh('dumpsys','activity','activities','|','grep','-i','resumed'))
    def call(s,m,**p):
        s.n+=1;i=s.n;s.w.send(json.dumps({'id':i,'method':m,'params':p}))
        while True:
            r=json.loads(s.w.recv())
            if r.get('method')=='Runtime.exceptionThrown':d=r['params']['exceptionDetails'];s.errs.append((d.get('exception',{}).get('description') or d.get('text',''))[:300])
            if r.get('method')=='Runtime.consoleAPICalled' and r['params']['type'] in('error','warning'):s.errs.append('console: '+' '.join(str(a.get('value',a.get('description','')))for a in r['params']['args'])[:300])
            if r.get('id')==i:return r.get('result',r)
    def js(s,e):
        r=s.call('Runtime.evaluate',expression=e,awaitPromise=True,returnByValue=True)
        if 'exceptionDetails' in r:raise RuntimeError(e[:80]+' -> '+str(r['exceptionDetails'].get('exception',{}).get('description'))[:300])
        return r.get('result',{}).get('value')
    def until(s,e,t=30):
        end=time.time()+t
        while time.time()<end:
            try:
                if s.js(e):return True
            except Exception as x:
                if 'closed' in repr(x).lower() or 'broken' in repr(x).lower():s.__init__()
            time.sleep(.4)
        return False
    def tap(s,q): # a real finger tap at the middle of something on the page
        r=s.js(f"(()=>{{const e=document.querySelector({json.dumps(q)});e.scrollIntoView({{block:'nearest'}});const r=e.getBoundingClientRect(),d=devicePixelRatio;return[(r.left+r.width/2)*d,(r.top+r.height/2)*d]}})()")
        o=top();sh('input','tap',str(int(r[0]+o[0])),str(int(r[1]+o[1])));time.sleep(.7)
def top(): # where the app's window starts on the screen
    m=re.search(r'mFrame=\[(\d+),(\d+)\]|(?:frame|Frames:.*?frame)=\[(\d+),(\d+)\]',sh('dumpsys','window','windows','|','grep','-A','30',PKG+'/'));g=[int(x) for x in m.groups() if x] if m else [0,0];return g[:2]
def front():return sh('dumpsys','activity','activities','|','grep','-iE','topResumedActivity|mResumedActivity|ResumedActivity:').replace('\n',' | ')[:260]
def launch():r=sh('am','start','-W','-n',PKG+'/.Main');return re.sub(r'\s+',' ',r)
READY="!!self.game&&document.getElementById('gl').style.visibility!='hidden'"
def stop():sh('input','keyevent','3');time.sleep(9);sh('am','force-stop',PKG);time.sleep(1)
def online(on):
    if API>=30:sh('cmd','connectivity','airplane-mode','disable' if on else 'enable')
    sh('svc','wifi','enable' if on else 'disable');sh('svc','data','enable' if on else 'disable');time.sleep(12 if on else 4)
def main():
    say('Android',sh('getprop','ro.build.version.release'),sh('wm','size'),sh('wm','density'));sh('settings','put','system','font_scale','1.3')
    try:want=json.load(urllib.request.urlopen('https://raw.githubusercontent.com/XM7md0GoX/road-squad/main/version.json?t='+str(time.time()),timeout=20))
    except Exception as e:want={'v':3};say('version.json',e)
    say('newest published version',want.get('v'),want.get('note'))
    # 1. the app he has now
    ok('the old app installs','Success' in adb('install','-r','test/old.apk'));say(launch());time.sleep(5);p=Page();old=p.js("!Object.hasOwn");say(p.js("navigator.userAgent"));
    if not old:
        ok('the old app starts',p.until(READY,60));say(p.js("(()=>{const g=document.createElement('canvas').getContext('webgl2');const x=g&&g.getExtension('WEBGL_debug_renderer_info');return[innerWidth,innerHeight,devicePixelRatio,g&&g.getParameter(x?x.UNMASKED_RENDERER_WEBGL:g.VERSION)].join(' ')})()"));shot('old-app')
        p.js("(()=>{if(!document.getElementById('duel').hidden)document.getElementById('dn').click();const P=game.P;P.lv=12;P.coins=4321;P.heroes={rook:1,volt:1};P.hero='volt';P.st.r=30;P.seen={...P.seen,app:1};game.save();game.menu('menu')})()");time.sleep(1);shot('old-app-progress')
    stop()
    # 2. the new app over it
    ok('the new app installs over it','Success' in adb('install','-r','test/new.apk'));say(launch());time.sleep(4);p=Page()
    if old:shot('old-engine');ok('an engine that is too old gets the message',"update Android System WebView" in (p.js("document.body.innerText") or ''),p.js("document.body.innerText"));return
    sh('settings','put','secure','immersive_mode_confirmations','confirmed')
    ok('the new app starts',p.until(READY+"&&!!self.ROADV",60));say('version',p.js("ROADV"),p.js("location.href"));ok('progress is still there',p.js("game.P.lv==12&&game.P.coins>=4321&&game.P.hero=='volt'"),p.js("JSON.stringify([game.P.lv,game.P.coins,game.P.hero])"));shot('new-app')
    p.js("(()=>{if(!document.getElementById('duel').hidden)document.getElementById('dn').click()})()")
    # 3. updates from the real repository
    if want.get('v',0)>3:
        ok('updates itself',p.until(f"self.ROADV=={want['v']}&&"+READY,90),p.js("ROADV+' '+ROADNOTE()"));time.sleep(3);shot('updated-by-itself');ok('progress is still there after the update',p.js("game.P.lv==12&&game.P.coins>=4321"));say(p.js("document.getElementById('res').innerText"))
    p.js("game.sheet('set',true)");time.sleep(1);p.tap('#upd');ok('asks the repository',p.until("/newest one|is ready|needs/.test(document.getElementById('updn').textContent)",40),p.js("document.getElementById('updn').textContent"));say(p.js("JSON.stringify(performance.getEntriesByType('resource').map(r=>[r.name.replace(/\\?.*/,''),r.duration|0,r.decodedBodySize]))"));p.js("document.getElementById('updn').scrollIntoView({block:'center'})");time.sleep(1);shot('settings')
    p.js("(async()=>{self.__a=[];for(const[u,h]of[['https://raw.githubusercontent.com/XM7md0GoX/road-squad/main/version.json'],['https://api.github.com/repos/XM7md0GoX/road-squad/contents/version.json',{Accept:'application/vnd.github.raw+json'}],['https://cdn.jsdelivr.net/gh/XM7md0GoX/road-squad@main/version.json']])try{const r=await fetch(u+'?t='+Date.now(),{headers:h||{}});__a.push(u.split('/')[2]+' '+r.status+' v'+JSON.parse(await r.text()).v)}catch(e){__a.push(u.split('/')[2]+' '+e)}})()");p.until("__a.length==3",40);a=p.js("__a.join(', ')");ok('all three addresses answer',a.count(' 200 v')==3,a)
    # 4. a run, with real fingers
    p.js("document.getElementById('sheet').hidden=true");p.js("game.menu('menu')");time.sleep(1);p.tap('#go');ok('a tap starts the level',p.until("game.mode=='play'",10));time.sleep(2);x=p.js("game.S.x");sh('input','swipe','300','1700','900','1700','500');time.sleep(.5);y=p.js("game.S.x");ok('a drag moves the squad',abs((y or 0)-(x or 0))>.3,(x,y));p.tap('#spd');ok('the speed button works',p.js("game.speed()")==2,p.js("game.speed()"))
    f=p.js("new Promise(r=>{let n=0,t=performance.now();const q=()=>{n++;performance.now()-t<4000?requestAnimationFrame(q):r(n/4)};q()})");say('pictures a second here, drawn without a graphics chip:',f,'picture step',p.js("game.clarity.level"));shot('run')
    sh('input','keyevent','4');time.sleep(1);ok('Back pauses',p.js("!document.getElementById('menu').hidden&&game.mode=='play'"));shot('paused');sh('input','keyevent','4');time.sleep(1);ok('Back goes on',p.js("document.getElementById('menu').hidden"))
    sh('input','keyevent','3');time.sleep(3);say('home:',front());say(launch());time.sleep(2);ok('the run is still there after a visit to the home screen',p.js("game.mode=='play'"));shot('back-from-home')
    # 5. the page's engine is shut down by the phone
    say(adb('root'));time.sleep(3);adb('wait-for-device');q=sh('ps','-A','-o','PID,NAME','|','grep','-i','sandboxed');say('engines:',q.replace('\n',' | '));k=[l.split()[0] for l in q.splitlines() if 'webview' in l.lower()]
    if k:
        p.js("game.save()");time.sleep(7);sh('kill','-9',*k);time.sleep(6);say('front:',front());p=Page();ok('starts again after its engine was shut down',p.until(READY,60));ok('and offers the run back',p.js("!!game.card"),p.js("document.getElementById('dt').textContent"));shot('engine-restarted')
    # 6. leaving, sharing, a link in the browser
    p.js("(()=>{if(!document.getElementById('duel').hidden)document.getElementById('dn').click();if(!document.getElementById('loot').hidden)document.getElementById('lok').click();if(game.mode!='menu')game.menu('menu')})()");time.sleep(1);p.js("game.sheet('rank',true)");time.sleep(1);p.tap('#send');time.sleep(4);f=front();shot('share');ok('the share sheet opens','roadsquad' not in f.split('|')[0],f);sh('input','keyevent','4');time.sleep(2)
    if PKG not in front():launch();time.sleep(2)
    p.js("location.href='app:open?'+encodeURIComponent('https://example.com/')");time.sleep(8);f=front();shot('browser');ok('a link opens in the browser',PKG not in f.split('|')[0],f);sh('input','keyevent','4');time.sleep(2);sh('input','keyevent','3');time.sleep(1);launch();time.sleep(3)
    p=Page();p.js("(()=>{document.getElementById('sheet').hidden=true;game.menu('menu')})()");time.sleep(1);sh('input','keyevent','4');time.sleep(3);f=front();ok('Back on the title screen leaves the app',PKG not in f.split('|')[0],f);launch();time.sleep(2);ok('and it is still running when opened again',p.js("game.mode=='menu'"))
    say('page errors so far:',p.errs[:10])
    # 7. no internet
    v=p.js("ROADV");stop();online(False);say(launch());time.sleep(3);p=Page();ok('starts without internet',p.until(READY,60) and p.js("ROADV")==v,p.js("ROADV"));p.js("(()=>{if(!document.getElementById('duel').hidden)document.getElementById('dn').click();game.sheet('set',true)})()");time.sleep(1);p.tap('#upd');ok('says so when asked',p.until("/Check your internet/.test(document.getElementById('updn').textContent)",40),p.js("document.getElementById('updn').textContent"));ok('the lettering is there without internet',p.js("document.fonts.check('20px \"Lilita One\"')&&[...document.fonts].some(f=>f.status=='loaded')"));shot('offline');online(True)
    # 8. a phone with a camera hole
    stop();o=sh('cmd','overlay','list','|','grep','-i','cutout').splitlines();say('camera holes:',[x.strip() for x in o]);h=[x.split()[-1] for x in o if x.strip().endswith('.hole') or x.strip().endswith('emulation.corner') or x.strip().endswith('emulation.tall')]
    for c in sorted(h,key=lambda c:not c.endswith('.hole'))[:1]:
        sh('cmd','overlay','enable',c);time.sleep(5);say(launch());time.sleep(4);p=Page();p.until(READY,60);say(c,p.js("(()=>{const i=document.createElement('i');i.style.cssText='position:fixed;padding-top:env(safe-area-inset-top,0px)';document.body.append(i);const v=getComputedStyle(i).paddingTop;i.remove();return[innerWidth,innerHeight,screen.height,v].join(' ')})()"));p.js("(()=>{if(!document.getElementById('duel').hidden)document.getElementById('dn').click();game.menu('menu')})()");time.sleep(1);shot('camera-hole-title');p.js("game.start()");time.sleep(3);shot('camera-hole-run');sh('cmd','overlay','disable',c);time.sleep(3)
    # 9. a new phone
    adb('uninstall',PKG);ok('installs on a new phone','Success' in adb('install','test/new.apk'));launch();time.sleep(4);p=Page();ok('starts on a new phone',p.until(READY,60));time.sleep(1);shot('new-phone');say('page errors:',p.errs[:10]);say(re.sub(r'\n\s*\n','\n',sh('dumpsys','meminfo',PKG))[:900])
try:main()
except Exception as e:
    import traceback;traceback.print_exc();score[1]+=1
    try:shot('stopped-here');say(front())
    except Exception as x:print(x)
say(score[0],'passed,',score[1],'failed')
