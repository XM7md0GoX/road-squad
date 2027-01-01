# drives the real app on a virtual phone: installs the old app, makes progress, updates it, plays, goes offline, crashes the page's engine
import subprocess,json,time,urllib.request,os,sys,re
import websocket
OUT,API=sys.argv[1],int(sys.argv[2]);PKG='com.roadsquad.game';T0=time.time();score=[0,0]
def sh(*a,t=60):
    try:r=subprocess.run(['adb','shell',' '.join(a)],capture_output=True,text=True,timeout=t,errors='replace');return(r.stdout+r.stderr).strip() # the phone's own shell reads the line, so quotes and pipes work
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
        s.errs=[];s.n=0;born=time.time();end=born+wait;last=''
        while time.time()<end:
            pid=sh('pidof',PKG).split()
            if pid:
                try:
                    adb('forward','--remove-all');adb('forward','tcp:9333',f'localabstract:webview_devtools_remote_{pid[0]}')
                    L=json.load(urllib.request.urlopen('http://127.0.0.1:9333/json/list',timeout=5));u=[x for x in L if x.get('type')=='page'][0]['webSocketDebuggerUrl']
                    s.w=websocket.create_connection(u,timeout=30,suppress_origin=True);s.call('Runtime.enable');s.pid=pid[0];return
                except Exception as e:last=repr(e)
            elif time.time()-born>12:born=time.time();say('the app is not running, opening it again |',front());sh('am','start','-W','-n',PKG+'/.Main') # Play services restarting on a fresh phone takes other apps down with it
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
    def ask(s,e,t=20): # like js, but patient while the page is just being replaced by a newer version
        end=time.time()+t
        while True:
            try:return s.js(e)
            except Exception:
                if time.time()>end:raise
                time.sleep(.6)
    def until(s,e,t=30):
        end=time.time()+t
        while time.time()<end:
            try:
                if s.js(e):return True
            except Exception as x:
                if 'closed' in repr(x).lower() or 'broken' in repr(x).lower():s.__init__()
            time.sleep(.4)
        return False
    def tap(s,q,done='true',tries=6): # a real finger tap in the middle of something on the page, repeated until it has worked: these phones draw very slowly
        for k in range(tries):
            r=s.js(f"(()=>{{const e=document.querySelector({json.dumps(q)});if(!e)return null;e.scrollIntoView({{block:'nearest'}});const r=e.getBoundingClientRect(),d=devicePixelRatio;return[(r.left+r.width/2)*d,(r.top+r.height/2)*d]}})()")
            if r:sh('input','tap',str(int(r[0])),str(int(r[1])))
            if s.until(done,5):return True
        return False
def road(p,n): # is there really a picture? looks at the photo of the screen, away from the buttons
    shot(n);from PIL import Image
    i=Image.open(f'{OUT}/{num[0]:02d}-{n}.png').convert('RGB');w,h=i.size;d=[i.getpixel((int(w*x),int(h*y))) for x,y in((.5,.42),(.3,.5),(.7,.5),(.5,.62),(.15,.35),(.85,.4))]
    ok('the road is visible: '+n,sum(sum(q)>24 for q in d)>=4,str(d)+' repaired '+str(p.js("game.clarity.sick"))+' times, without smooth edges: '+str(p.js("game.clarity.plain")))
def front():return re.sub(r'\s+',' ',sh("dumpsys activity activities | grep -E 'topResumedActivity|mResumedActivity' | head -2"))[:260]
def launch():r=sh('am','start','-W','-n',PKG+'/.Main');return re.sub(r'\s+',' ',r)
READY="!!self.game&&document.getElementById('gl').style.visibility!='hidden'"
def stop():sh('input','keyevent','3');time.sleep(9);sh('am','force-stop',PKG);time.sleep(1)
def online(on):
    if API>=30:sh('cmd','connectivity','airplane-mode','disable' if on else 'enable')
    sh('svc','wifi','enable' if on else 'disable');sh('svc','data','enable' if on else 'disable');time.sleep(12 if on else 4)
def small():sh('wm','size','540x1170');sh('wm','density','220');time.sleep(3) # a quarter of the dots, so the game runs faster here
def main():
    say('Android',sh('getprop','ro.build.version.release'),sh('wm','size'),sh('wm','density'));sh('settings','put','system','font_scale','1.3')
    want={'v':0};least=int(open('test/expect.txt').read())
    for k in range(45): # GitHub hands out the old file for up to five minutes after a push
        try:want=json.load(urllib.request.urlopen('https://raw.githubusercontent.com/XM7md0GoX/road-squad/main/version.json?t='+str(time.time()),timeout=20))
        except Exception as e:say('version.json',e)
        if want['v']>=least:break
        time.sleep(10)
    say('newest published version',want.get('v'),want.get('note'))
    # 1. the app he has now
    ok('the old app installs','Success' in adb('install','-r','test/old.apk'));say(launch());time.sleep(5);p=Page();old=p.js("!Object.hasOwn");say(p.js("navigator.userAgent"));
    if not old:
        ok('the old app starts',p.until(READY,60));say(p.js("(()=>{const g=document.createElement('canvas').getContext('webgl2');const x=g&&g.getExtension('WEBGL_debug_renderer_info');return[innerWidth,innerHeight,devicePixelRatio,g&&g.getParameter(x?x.UNMASKED_RENDERER_WEBGL:g.VERSION)].join(' ')})()"));shot('old-app')
        p.js("(()=>{for(let i=0;i<7&&!document.getElementById('duel').hidden;i++)document.getElementById('dn').click();const P=game.P;P.lv=P.top=12;P.coins=4321;P.heroes={rook:1,volt:1};P.hero='volt';P.st.r=30;P.seen={...P.seen,app:1};game.save();game.menu('menu')})()");time.sleep(1);shot('old-app-progress')
    stop()
    # 2. the new app over it
    ok('the new app installs over it','Success' in adb('install','-r','test/new.apk'));say(launch());time.sleep(4);p=Page()
    if old:shot('old-engine');ok('an engine that is too old gets the message',"update Android System WebView" in (p.js("document.body.innerText") or ''));say('height given by the app:',p.js("location.hash"),p.js("[innerWidth,innerHeight,devicePixelRatio].join(' ')"));return
    sh('settings','put','secure','immersive_mode_confirmations','confirmed')
    ok('the new app starts',p.until(READY+"&&!!self.ROADV",60));say('version',p.ask("ROADV"),p.ask("location.href"));ok('progress is still there',p.ask("game.P.lv==12&&game.P.coins>=4321&&game.P.hero=='volt'"),p.ask("JSON.stringify([game.P.lv,game.P.coins,game.P.hero])"));shot('new-app')
    HOLE="(()=>{const i=document.createElement('i');i.style.cssText='position:fixed;padding-top:env(safe-area-inset-top,0px)';document.body.append(i);const v=getComputedStyle(i).paddingTop;i.remove();const h=document.getElementById('hud');return['page',innerWidth+'x'+innerHeight,'screen',screen.width+'x'+screen.height,'engine says',v,'app says',JSON.parse(localStorage.getItem('roadsquad-app')).top/devicePixelRatio,'buttons start at',h.firstElementChild.getBoundingClientRect().top].join(' ')})()"
    x=p.ask(HOLE);m=re.search(r'app says ([\d.]+) buttons start at ([\d.]+)',x);ok('the buttons keep clear of the camera hole',m and float(m[1])>20 and float(m[2])>=float(m[1])+8,x)
    p.js("(()=>{for(let i=0;i<7&&!document.getElementById('duel').hidden;i++)document.getElementById('dn').click()})()")
    # 3. updates from the real repository
    if want.get('v',0)>3:
        ok('updates itself',p.until(f"self.ROADV=={want['v']}&&"+READY,120),p.js("ROADV+' '+ROADNOTE()"));time.sleep(4);shot('updated-by-itself');ok('progress is still there after the update',p.js("game.P.lv==12&&game.P.coins>=4321"));x=p.ask(HOLE);m=re.search(r'app says ([\d.]+) buttons start at ([\d.]+)',x);ok('and the buttons still keep clear',m and float(m[2])>=float(m[1])+8,x);say('note:',p.js("document.getElementById('res').innerText"));say(p.js("localStorage.getItem('roadsquad-app').slice(0,300)"));road(p,'title-after-update')
    p.js("(async()=>{self.__a=[];for(const[u,h]of[['https://raw.githubusercontent.com/XM7md0GoX/road-squad/main/version.json'],['https://api.github.com/repos/XM7md0GoX/road-squad/contents/version.json',{Accept:'application/vnd.github.raw+json'}],['https://cdn.jsdelivr.net/gh/XM7md0GoX/road-squad@main/version.json']])try{const r=await fetch(u+'?t='+Date.now(),{headers:h||{}});__a.push(u.split('/')[2]+' '+r.status+' v'+JSON.parse(await r.text()).v)}catch(e){__a.push(u.split('/')[2]+' '+e)}})()");p.until("__a.length==3",40);say('addresses:',p.js("__a.join(', ')"))
    stop();small();say(launch());time.sleep(3);p=Page();p.until(READY,60);say(p.ask(HOLE));p.js("(()=>{for(let i=0;i<7&&!document.getElementById('duel').hidden;i++)document.getElementById('dn').click();game.sheet('set',true)})()");time.sleep(1);p.js("self.__b=0;addEventListener('click',e=>{if(e.target.id=='upd')__b++},true)");ok('a tap on Check now',p.tap('#upd','__b>0'));ok('asks the repository',p.until("/newest one|is ready|needs the new app/.test(document.getElementById('updn').textContent)",40),p.js("document.getElementById('updn').textContent"));shot('settings')
    # 4. a run, with real fingers
    p.js("(()=>{document.getElementById('sheet').hidden=true;game.P.up=[60,60,40];game.menu('menu')})()");time.sleep(1);ok('a tap starts the level',p.tap('#go',"game.mode=='play'"));time.sleep(1);p.js("game.S.picks=99");x=p.js("game.S.x");sh('input swipe 270 850 480 850 900');time.sleep(1.5);y=p.js("game.S.x");ok('a drag moves the squad',abs((y or 0)-(x or 0))>.3,(x,y));ok('the speed button works',p.tap('#spd',"game.speed()==2"))
    f=p.js("new Promise(r=>{let n=0,t=performance.now();const q=()=>{n++;performance.now()-t<4000?requestAnimationFrame(q):r(n/4)};q()})");say('pictures a second here, drawn without a graphics chip:',f,'picture step',p.js("game.clarity.level"));road(p,'run')
    PAUSED="!document.getElementById('menu').hidden&&game.mode=='play'"
    ok('shots hit and enemies fall',p.until('game.S.kills>2',60),p.js("'soldiers '+game.S.n+', beaten '+game.S.kills+', '+game.mode"));sh('input keyevent 4');ok('Back pauses',p.until(PAUSED,12));time.sleep(1);shot('paused');sh('input keyevent 4');ok('Back goes on',p.until("document.getElementById('menu').hidden",12))
    sh('input keyevent 3');time.sleep(3);say('home:',front());say(launch());ok('the run is still there after a visit to the home screen',p.until("game.mode=='play'",15),p.js("game.mode"));time.sleep(2);sh('input keyevent 4');time.sleep(3);road(p,'back-from-home')
    # 5. the page's engine is shut down by the phone
    say('run so far:',p.js("game.S.t.toFixed(1)+' s, '+game.mode"));p.js("game.pause(true);game.save()");time.sleep(8)
    for k in range(4):
        x=adb('root',t=40);say(x);time.sleep(4);adb('wait-for-device',t=60);time.sleep(2)
        if sh('id -u')=='0':break
    q=sh("ps -A -o PID,NAME | grep -i sandboxed");say('engines:',q.replace('\n',' | '));k=[l.split()[0] for l in q.splitlines() if 'webview' in l.lower()];before=sh('pidof',PKG)
    if k:
        x=sh('kill -9',*k);say('kill',x or 'done');time.sleep(8);say('app process before and after:',before,sh('pidof',PKG),'front:',front());p=Page();ok('starts again after its engine was shut down',p.until(READY,60));ok('and offers the run back',p.until("!!game.card",10),p.js("document.getElementById('dt').textContent+' / '+JSON.stringify(game.P.open&&game.P.open.c)"));shot('engine-restarted')
    # 6. leaving, sharing, a link in the browser
    HOME="(()=>{for(let i=0;i<7&&!document.getElementById('duel').hidden;i++)document.getElementById('dn').click();if(!document.getElementById('loot').hidden)document.getElementById('lok').click();document.getElementById('sheet').hidden=true;if(!document.getElementById('pick').hidden)document.getElementById('pick').hidden=true;if(game.mode!='menu')game.menu('menu')})()"
    p.js(HOME);time.sleep(2);p.js("game.P.name='Omar';game.sheet('rank',true)");time.sleep(1);p.js("self.__b=0;addEventListener('click',e=>{if(e.target.closest('#send'))__b++},true)");p.tap('#send','__b>0');time.sleep(5);f=front();shot('share');ok('the share sheet opens','roadsquad' not in f and f!='',f);sh('input keyevent 4');time.sleep(2)
    if PKG not in front():launch();time.sleep(2)
    p.js("setTimeout(()=>location.href='app:open?'+encodeURIComponent('https://github.com/XM7md0GoX/road-squad'),50)");time.sleep(9);f=front();shot('browser');ok('a link opens in the browser',PKG not in f and f!='',f);sh('input keyevent 3');time.sleep(2);launch();time.sleep(3)
    p=Page();p.js(HOME);time.sleep(2);sh('input keyevent 4');time.sleep(4);f=front();ok('Back on the title screen leaves the app',PKG not in f and f!='',f);launch();time.sleep(2);p=Page();ok('and it is still running when opened again',p.until("game.mode=='menu'",10))
    say('page errors so far:',p.errs[:10])
    # 7. no internet
    v=p.js("ROADV");stop();online(False);say(launch());time.sleep(3);p=Page();ok('starts without internet, same version',p.until(READY,60) and p.js("ROADV")==v,p.js("ROADV+' '+localStorage.getItem('roadsquad-app').slice(0,260)"));p.js("(()=>{for(let i=0;i<7&&!document.getElementById('duel').hidden;i++)document.getElementById('dn').click();game.sheet('set',true);self.__b=0;addEventListener('click',e=>{if(e.target.id=='upd')__b++},true)})()");time.sleep(1);p.tap('#upd','__b>0');ok('says so when asked',p.until("/Check your internet/.test(document.getElementById('updn').textContent)",40),p.js("document.getElementById('updn').textContent"));ok('the lettering is there without internet',p.js("document.fonts.check('20px \"Lilita One\"')&&[...document.fonts].some(f=>f.status=='loaded')"));shot('offline');online(True)
    # 8. the finished app over all that, at full size again
    sh('wm size reset');sh('wm density reset');time.sleep(3);stop();ok('the finished app installs over it','Success' in adb('install','-r','test/final.apk'));launch();time.sleep(4);p=Page();ok('it starts',p.until(READY,60));say('version',p.js("ROADV"),p.js("location.href"),p.js("localStorage.getItem('roadsquad-app').slice(0,200)"));ok('nothing old left behind',p.until("Object.keys(localStorage).filter(k=>k.startsWith('roadsquad-page')).length==0",40));ok('progress survived everything',p.js("game.P.lv==12&&game.P.coins>=4321&&game.P.name=='Omar'"),p.js("JSON.stringify([game.P.lv,game.P.coins,game.P.name])"));p.js("(()=>{for(let i=0;i<7&&!document.getElementById('duel').hidden;i++)document.getElementById('dn').click()})()");time.sleep(3);road(p,'finished-app');p.js("game.start()");time.sleep(5);road(p,'finished-app-run')
    # 9. a new phone
    adb('uninstall',PKG);ok('installs on a new phone','Success' in adb('install','test/final.apk'));launch();time.sleep(4);p=Page();ok('starts on a new phone',p.until(READY,60));time.sleep(1);shot('new-phone');ok('asks about progress from the link',p.js("document.getElementById('dt').textContent")=='Played before?',p.js("document.getElementById('dt').textContent"))
    p.js("(()=>{document.getElementById('dn').click();game.start()})()");time.sleep(6);road(p,'first-level')
    # 10. a big crowd, then everything in Arabic
    p.js("(()=>{const S=game.S;S.picks=99;self.__crowd=setInterval(()=>{if(game.mode=='play'){game.S.n=160;game.S.over=0}},60)})()");time.sleep(7);road(p,'crowd');say('crowd:',p.js("[game.S.men.length,game.clarity.level,JSON.stringify(game.P.look)].join(' ')"));p.js("clearInterval(self.__crowd)")
    p.js("(()=>{const P=game.P;P.lv=P.top=12;P.st.r=30;P.seen={...P.seen,door1:1,door2:1,lang:1};game.menu('menu');game.speakUp('ar')})()");time.sleep(3);shot('arabic-title');ok('the title is in Arabic',p.js("document.documentElement.dir=='rtl'&&!/[a-z]{3}/i.test(document.getElementById('menu').innerText)"),p.js("document.getElementById('menu').innerText"));ok('with its own letters',p.js("document.fonts.check('20px Lalezar','\u0641')"))
    p.js("(()=>{game.start();game.S.picks=99;game.S.n=60})()");time.sleep(2);shot('arabic-start');time.sleep(3);p.js("game.grant('drone')");time.sleep(1);road(p,'arabic-run');p.js("game.sheet('rank',true)");time.sleep(2);shot('arabic-ranks');p.js("document.getElementById('shut').click()");
    # 11. the new places with their bosses, the stall on the endless road, an elite level
    p.js("(()=>{const P=game.P;P.lv=P.top=24;P.sr='3'.repeat(23);P.coins=5000;game.speakUp('en');game.menu('menu')})()");time.sleep(1)
    for lv,kind in((11,8),(14,9),(17,10),(20,11)):
        p.js("(()=>{clearInterval(self.__c);game.start(false,false,%d);const S=game.S;S.picks=99;S.cap=1;S.t=S.len-1;for(let i=0;i<900&&!(S.boss&&S.boss.z>-30);i++){S.n=90;S.over=0;if(S.boss)S.boss.hp=S.boss.max;game.step(1/60)}S.ban=null;self.__c=setInterval(()=>{if(game.mode!='play')return;const S=game.S;S.n=90;S.over=0;if(S.boss)S.boss.hp=Math.max(S.boss.hp,S.boss.max*.6)},60)})()"%lv);time.sleep(6);road(p,'level-%d'%lv);ok('level %d has its own boss'%lv,p.js("game.S.boss?game.S.boss.kind:-1")==kind,p.js("game.S.boss?game.S.boss.kind:-1"));p.js("(()=>{clearInterval(self.__c);game.menu('menu')})()");time.sleep(.5)
    p.js("(()=>{game.start(true);const S=game.S;S.picks=99;S.n=S.top=80;S.stage=2;S.stall={z:-30,s:1,done:false};for(let i=0;i<30;i++)game.step(1/60);S.ban=null})()");time.sleep(2);road(p,'stall');p.js("for(let i=0;i<400&&document.getElementById('pick').hidden;i++)game.step(1/60)");ok('the stall opens its card',p.until("!document.getElementById('pick').hidden&&document.getElementById('pt').textContent=='Roadside stall'",25));time.sleep(1);shot('stall-card');p.js("document.getElementById('card1').click()");ok('and sells soldiers',p.js("document.getElementById('pick').hidden&&game.S.n>80"),p.js("game.S.n"))
    p.js("(()=>{game.menu('menu');game.sheet('map',true);document.querySelector('[data-mt=lv]').click()})()");time.sleep(1);shot('map');p.js("document.querySelector('[data-play=\"5\"]').click()");time.sleep(1);shot('elite-card');p.tap('#de',"game.mode=='play'&&game.S.el==1");time.sleep(5);road(p,'elite-level');ok('the elite level runs',p.js("game.S.el==1&&game.S.lv==5"))
    
    # 12. special soldiers, the fork, pets, and the ghost on the endless road
    p.js("(()=>{const P=game.P;P.pets={cat:1,turtle:1,falcon:1,camel:1};P.pet='camel';game.menu('menu');game.start(false,false,11);const S=game.S;S.picks=99;S.cap=1;S.ways=9;S.sp={shield:4,sniper:4,rocket:4};for(let i=0;i<120;i++){S.n=70;S.over=0;game.step(1/60)}S.items=[];S.ban=null;game.crossroads();for(const q of S.items)q.z=-20;self.__c=setInterval(()=>{if(game.mode=='play'){game.S.n=70;game.S.over=0}},60)})()");time.sleep(4);road(p,'special-soldiers-and-fork');ok('special soldiers walk along',p.js("game.S.sp.shield+game.S.sp.sniper+game.S.sp.rocket")>=9,p.js("JSON.stringify(game.S.sp)"))
    p.js("(()=>{const S=game.S;const r=S.items.find(q=>q.risk);for(let i=0;i<400&&!S.way;i++){S.tx=r?r.x:2;S.n=70;S.over=0;game.step(1/60)}})()");time.sleep(2);road(p,'dangerous-way');ok('the dangerous way counts down',p.js("!!game.S.way&&game.S.way.risk==1&&/Danger/.test(document.getElementById('next').textContent)"),p.js("JSON.stringify(game.S.way)+document.getElementById('next').textContent"))
    p.js("(()=>{clearInterval(self.__c);const P=game.P;P.pet='falcon';P.tr='1ABCDEFGHIJ';P.tm=1000;P.th='volt';game.menu('menu')})()");time.sleep(2);road(p,'title-with-falcon');p.js("(()=>{game.start(true);const S=game.S;S.picks=99;S.scroll=300;for(let i=0;i<60;i++){S.n=40;S.over=0;game.step(1/60)}S.ban=null})()");time.sleep(3);road(p,'ghost');ok('a ghost races along',p.js("!!game.S.race&&game.S.race.me==1&&game.S.scroll<game.S.race.m"));p.js("(()=>{game.menu('menu');game.sheet('hero',true);document.querySelector('[data-ht=p]').click()})()");time.sleep(1.5);shot('pets')
    # 13. rebirth, Glory, two heroes with two buttons, several pets, Mythic gear
    p.js("(()=>{const P=game.P;P.lv=P.top=27;P.sr='2'.repeat(26);P.sc=99;P.rb=0;P.gl=0;P.sk={};P.coins=4000;P.up=[9,9,9];P.heroes={...P.heroes,titan:2,orbit:3};P.hero='orbit';P.hero2='';P.pets={camel:2,cat:1};P.pet='camel';P.pp=[];document.getElementById('sheet').hidden=true;game.menu('menu')})()");time.sleep(2);shot('title-with-rebirth')
    ok('the rebirth button opens its page',p.tap('#glo',"!document.getElementById('sheet').hidden&&!!document.querySelector('[data-birth]')"));time.sleep(1);shot('rebirth-page');p.js("document.querySelector('[data-birth]').click()");time.sleep(1);ok('it asks first',p.js("!document.getElementById('duel').hidden&&/without coins/.test(document.getElementById('dp').textContent)"));shot('rebirth-question')
    ok('reborn',p.tap('#dy',"game.P.rb==1&&game.P.lv==1&&game.P.gl>30&&!document.getElementById('loot').hidden"),p.js("JSON.stringify([game.P.rb,game.P.lv,game.P.gl])"));time.sleep(3);shot('reborn');p.tap('#lok',"document.getElementById('loot').hidden");time.sleep(1);p.js("document.querySelector('[data-skill=might]').click()");time.sleep(1);shot('glory-skills');ok('Glory buys a skill',p.js("game.P.sk.might==1"))
    p.js("(()=>{const P=game.P;P.rb=4;P.hero2='titan';P.pets={camel:2,cat:1,falcon:2};P.pet='camel';P.pp=['cat','falcon'];P.items={...P.items,staff:5,frost:3,horn:3,crown:5};P.gear=['staff','frost','horn','crown'];document.getElementById('sheet').hidden=true;game.menu('menu');game.start(false,false,20);const S=game.S;S.picks=99;S.cap=1;S.ways=9;for(let i=0;i<200;i++){S.n=70;S.over=0;game.step(1/60)}S.ab=S.ab2=0;S.ban=null;self.__c=setInterval(()=>{if(game.mode=='play'){game.S.n=70;game.S.over=0}},60)})()");time.sleep(4);road(p,'two-heroes')
    ok('the second button works by itself',p.tap('#abil2',"game.S.titan>0&&game.S.ab2>0"),p.js("JSON.stringify([game.S.titan,game.S.ab,game.S.ab2])"));time.sleep(1);road(p,'giant-beside-the-hero');p.js("clearInterval(self.__c);game.menu('menu')");time.sleep(1)
    # 14. Last stand: the wall, a choice after the wave, turrets and the mortar
    p.js("(()=>{const P=game.P;P.seen={...P.seen,hold:1};P.lf={...P.lf,h:0};document.getElementById('sheet').hidden=true;game.menu('menu')})()");time.sleep(1);ok('Last stand starts from the title screen',p.tap('#hold',"game.mode=='play'&&!!game.S.hold"));p.js("(()=>{for(let i=0;i<60*12&&document.getElementById('pick').hidden;i++){game.S.n=40;game.step(1/60)}})()");time.sleep(2);road(p,'last-stand');ok('the first wave is under way',p.js("game.S.hold.w==1&&['fight','rest'].includes(game.S.hold.st)"),p.js("JSON.stringify([game.S.hold.w,game.S.hold.st])"))
    p.js("(()=>{const S=game.S;S.hold.q=[];S.hold.sup=[];for(const f of S.foes)f.dead=true;for(let i=0;i<60*4&&document.getElementById('pick').hidden;i++)game.step(1/60)})()");ok('after the wave there is a choice',p.until("!document.getElementById('pick').hidden",15));time.sleep(1);shot('last-stand-choice');ok('a tap takes it',p.tap('#card0',"document.getElementById('pick').hidden"))
    p.js("(()=>{const S=game.S,h=S.hold;h.w=8;h.thick=4;h.max=260;h.hp=150;h.spk=2;h.mor=2;S.tur=[];for(let i=0;i<4;i++)game.turret(i);h.tur=4;for(let i=0;i<60*7&&document.getElementById('pick').hidden;i++){S.n=70;game.step(1/60)}S.ban=null;self.__c=setInterval(()=>{if(game.mode=='play'&&game.S.hold){game.S.n=70;game.S.hold.hp=150}},60)})()");time.sleep(3);road(p,'last-stand-wave-9');ok('wave 9 is fought at the wall',p.js("game.S.hold.w==9&&game.S.tur.length>=4"),p.js("JSON.stringify([game.S.hold.w,game.S.tur.length])"));p.js("clearInterval(self.__c);game.menu('menu')");time.sleep(1)
    say('page errors:',p.errs[:10]);say(re.sub(r'\n\s*\n','\n',sh('dumpsys meminfo',PKG))[:900])
def google(): # Google's services update themselves on a fresh virtual phone, and Android then stops every app that uses their fonts
    return any(PKG in l and 'in dying proc com.google.android.gms' in l for l in sh('logcat','-d').split('\n'))
def careful():
    for k in range(3):
        try:return main()
        except Exception:
            if k>1 or not google():raise
            say("Google's services stopped the app. Starting over");score[:]=[0,0];sh('logcat','-c');time.sleep(20);adb('uninstall',PKG)
try:careful()
except Exception as e:
    import traceback;traceback.print_exc();score[1]+=1
    try:shot('stopped-here');say(front())
    except Exception as x:print(x)
say(score[0],'passed,',score[1],'failed')
