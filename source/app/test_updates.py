# needs Python's playwright with Chromium: python3 test_updates.py [game page]
# the app on a pretend phone and a pretend GitHub: updates, a run in progress, damaged and broken versions, blocked and stale addresses, no internet, a new APK
import sys,json,os,threading,http.server,functools,time,shutil
from make import page,boot,mark,HERE
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] # draws without a graphics chip
from playwright.sync_api import sync_playwright
LINK=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'..','road-squad.html');PICS=os.environ.get('PICS','/tmp');APP='/tmp/t_app';HUB='/tmp/t_hub';HUB2='/tmp/t_hub2';WHERE='http://127.0.0.1:8125/ http://127.0.0.1:8126/'
for d in(APP,HUB,HUB2):shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
asked=[]
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(s):s.send_header('Access-Control-Allow-Origin','*');s.send_header('Cache-Control','no-store' if s.directory==APP else 'max-age=300');super().end_headers() # the pages inside an app are never cached; GitHub's are, for five minutes
    def do_GET(s):
        if s.directory!=APP:asked.append((s.directory[-1],s.path.split('?')[0]))
        if s.directory in down:s.send_error(503);return
        if s.directory!=APP and s.path.startswith('/game.html'):time.sleep(late[0])
        super().do_GET()
    def log_message(s,*a):pass
down=set();late=[0]
def serve(d,port):q=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(H,directory=d));threading.Thread(target=q.serve_forever,daemon=True).start();return q
def put(d,f,t):open(os.path.join(d,f),'w',encoding='utf8',newline='\n').write(t)
def install(v,shell):put(APP,'index.html',boot(v,shell));put(APP,'game.html',page(LINK,v,WHERE))
def publish(v,note='',change=lambda t:t,h=None,shell=0,to=(HUB,HUB2),only=None):
    t=change(page(LINK,v,WHERE))
    for d in to:
        if only!='version.json':put(d,'game.html',t)
        if only!='game.html':put(d,'version.json',json.dumps({'v':v,'n':len(t.encode('utf-16-le'))//2,'h':h or mark(t),'shell':shell,'note':note,'apk':'https://example.com/Road-squad.apk'}))
score=[0,0]
def ok(n,c,x=''):score[not c]+=1;print('PASS' if c else 'FAIL',n,'' if c else x,flush=True)
serve(APP,8124);serve(HUB,8125);serve(HUB2,8126)
END="self.game={"
def cut(t,js):i=t.rindex(END);return t[:i]+js+t[i:]
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS);c=b.new_context(viewport={'width':360,'height':652},has_touch=True,is_mobile=True);pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));gone=[]
    cd=c.new_cdp_session(pg);cd.send('Page.enable');cd.on('Page.frameRequestedNavigation',lambda e:gone.append(e['url']));cd.on('Page.frameScheduledNavigation',lambda e:gone.append(e['url']))
    def start(wait=2600,at=''):
        try:pg.goto('about:blank')
        except Exception:pass
        pg.goto('http://127.0.0.1:8124/index.html'+at,wait_until='domcontentloaded');pg.wait_for_timeout(wait)
    V=lambda:pg.evaluate("self.ROADV");A=lambda:json.loads(pg.evaluate("localStorage.getItem('roadsquad-app')"));runs=lambda:pg.evaluate("!!self.game&&game.mode=='menu'&&document.getElementById('gl').style.visibility!='hidden'");vs=lambda:[q['v'] for q in A()['list']]
    def until(js,s=20):
        t=time.time()
        while time.time()-t<s:
            try:
                if pg.evaluate(js):return True
            except Exception:pass
            pg.wait_for_timeout(200)
        return False
    def settings():pg.evaluate("game.sheet('set',true)")
    def check():settings();pg.tap('#upd');pg.wait_for_timeout(900);return pg.inner_text('#updn')
    TOP=lambda:pg.evaluate("parseFloat(getComputedStyle(document.getElementById('hud')).paddingTop)")
    PLAY='''()=>{const stop=self.__stop;self.__stop=1;const P=game.P,keep=JSON.stringify(P);P.lv=5;P.up=[25,25,25];P.seen=Object.fromEntries("slime bomber shield bat spitter healer roller mole ghost frog flag truck goblin runner brute".split(" ").map(k=>[k,1]));game.start();const S=game.S;let top=0;for(let i=0;i<60*180&&game.mode=="play";i++){const c=document.getElementById("card0");if(!document.getElementById("pick").hidden&&c)c.click();const f=S.foes.filter(f=>!f.dead).sort((a,b)=>b.z-a.z)[0];S.tx=f?Math.max(-4,Math.min(4,f.x)):0;game.step(1/60);top=S.kills}const r=[game.mode,top];Object.assign(P,JSON.parse(keep));game.menu("menu");self.__stop=stop;return r}'''
    install(3,3);publish(3);start(at='#90');ok('keeps clear of the camera hole',TOP()==102,TOP());r=pg.evaluate(PLAY);ok('a level can be played to the end, shots hit and enemies fall',r[0] in('win','lose') and r[1]>30,r);start(at='#90');ok('starts with the game that came with it',V()==3 and runs() and pg.url.endswith('game.html'),pg.url)
    pg.evaluate("()=>{game.P.coins=777;game.P.lang='en';game.P.lv=9;game.P.st.r=5;game.save()}")
    if pg.evaluate("!document.getElementById('duel').hidden"):pg.evaluate("document.getElementById('dn').click()")
    t=check();ok('says when it is the newest',"This is the newest" in t,t);pg.screenshot(path=PICS+'/update-1.png')
    publish(4,'Test note: new boss');start(300);ok('fetches the new version and starts it by itself',until("self.ROADV==4&&!!self.game"),V());pg.wait_for_timeout(2500);ok('still clear of the camera hole after an update',TOP()==102,TOP());ok('progress is still there',pg.evaluate("game.P.coins==777&&game.P.lv==9"));ok('says what is new',"new boss" in pg.evaluate("document.getElementById('res').textContent"),pg.evaluate("document.getElementById('res').outerHTML"));q=A();ok('marked as running well',q['list'][0]['tries']==0 and q['list'][0].get('ran')==1 and 'before' not in q,q);pg.screenshot(path=PICS+'/update-2.png')
    start();ok('next start is the new version, without a second reload',V()==4 and runs());ok('says what is new only once',"new boss" not in pg.evaluate("document.getElementById('res').textContent"))
    publish(5,'');settings();pg.tap('#upd');until("document.getElementById('updn').textContent.includes('is ready')");ok('tells that it is ready','Version 5 is ready' in pg.inner_text('#updn'),pg.inner_text('#updn'));pg.wait_for_timeout(4500);ok('does not reload while a page is open',V()==4)
    pg.evaluate("()=>{document.getElementById('sheet').hidden=true;game.start();game.S.picks=99}");pg.wait_for_timeout(5500);ok('does not reload in the middle of a run',V()==4 and pg.evaluate("game.mode")=='play');pg.evaluate("game.menu('menu')");ok('starts it on the title screen',until("self.ROADV==5&&!!self.game"));pg.wait_for_timeout(1800);ok('keeps two versions at most',vs()==[5,4] and pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('roadsquad-page')).length")==2,A())
    publish(6,h='abc-def');start(5500);ok('a damaged download is not used',V()==5 and vs()==[5,4],A());t=check();ok('and says it did not arrive',"Couldn't get the update" in t,t)
    # GitHub right after an update: the first address already names the new version but still hands out the old page
    publish(6,'');publish(5,to=(HUB,),only='game.html');asked.clear();start(300);ok('an address with an old copy: the next one is used',until("self.ROADV==6&&!!self.game"),(V(),asked));pg.wait_for_timeout(1800)
    down.add(HUB);publish(7,'');start(300);ok('a blocked address: the next one is used',until("self.ROADV==7&&!!self.game"),V());pg.wait_for_timeout(1800);down.clear()
    # a version that can't start at all, one that stops half way after changing the progress, and one that never draws
    n=len(errs);publish(8,change=lambda t:cut(t,"§§"));start(300);until("self.ROADV==8",15);ok('a version with a typing mistake goes back by itself',until("self.ROADV==7&&!!self.game",25) and '8' in A()['bad'],A());pg.wait_for_timeout(1500);t=check();ok('and says so',"Version 8 didn't start on this phone" in t,t)
    publish(9,change=lambda t:cut(t,"P.hero='nobody';P.day={d:today(),m:[{k:'unknown',n:5,p:0,r:9}]};P.coins=1;save();throw Error('half way');"));start(300);until("self.ROADV==9",15);ok('one that stops half way goes back by itself',until("self.ROADV==7&&!!self.game",25),V());pg.wait_for_timeout(1500);ok('with the progress from before it',pg.evaluate("game.P.coins==777&&game.P.lv==9&&game.P.hero=='rook'") and runs() and 'before' not in A(),A())
    publish(10,change=lambda t:t.replace("if(cv.style.visibility)cv.style.visibility=''","",1).replace("function render(","function render(){throw Error('no picture')}function render0(",1));start(300);until("self.ROADV==10",15);ok('one that never draws goes back by itself',until("self.ROADV==7&&!!self.game",25),V());pg.wait_for_timeout(1200);pg.wait_for_timeout(5000);ok('and is not started again today',V()==7)
    # a slow phone: the first picture takes 14 seconds, which is no reason to go back
    n2=len(errs);publish(11,change=lambda t:cut(t,"const raf0=self.requestAnimationFrame;self.requestAnimationFrame=f=>performance.now()<14000?setTimeout(()=>self.requestAnimationFrame(f),500):raf0(f);"));start(300);until("self.ROADV==11",15);ok('a slow phone keeps the new version',until("self.ROADV==11&&!!self.game&&document.getElementById('gl').style.visibility!='hidden'",25) and '11' not in A()['bad'],A());pg.wait_for_timeout(2000);ok('and it counts as running well',A()['list'][0].get('ran')==1 and A()['list'][0]['tries']==0,A())
    # closed before it could go back: three starts are enough
    publish(12,change=lambda t:cut(t,"§§"));start(300);until("self.ROADV==12",15);seen=[]
    for i in range(3):start(700);seen.append(V())
    ok('three quick starts also end with the old version',seen[-1]==11,seen);pg.wait_for_timeout(2000);broken=errs[n:];del errs[n:]
    publish(13,'fixed');start(300);ok('the repaired version arrives',until("self.ROADV==13&&!!self.game"));pg.wait_for_timeout(2000)
    publish(14,shell=9);start(4500);t=check();ok('says when the new app is needed',V()==13 and 'needs the new app' in t and pg.inner_text('#upd')=='Get the new app',t);pg.screenshot(path=PICS+'/update-3.png');gone.clear();pg.tap('#upd');pg.wait_for_timeout(400);ok('and opens its download',any(u.startswith('app:open?https%3A%2F%2Fexample.com%2FRoad-squad.apk') for u in gone),gone)
    down.update((HUB,HUB2));start(3000);ok('works without internet',V()==13 and runs());t=check();ok('says so when asked',"Check your internet" in t,t);down.clear()
    install(15,4);start();ok('a newer APK wins over older downloads',V()==15 and runs() and vs()==[] and A()['shell']==4 and pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('roadsquad-page')).length")==0,A());ok('progress survived it all',pg.evaluate("game.P.coins==777&&game.P.lv==9"))
    # updates keep away from a running game
    publish(16);asked.clear();start(200);pg.evaluate("()=>{game.start();game.S.picks=99}");pg.wait_for_timeout(3500);ok('nothing is looked up during a run',not asked and V()==15 and pg.evaluate("game.mode")=='play',asked);pg.evaluate("game.pause(true)");ok('a paused run is a good moment to fetch it',until("(localStorage.getItem('roadsquad-app')||'').includes('\"v\":16')",8),asked);pg.wait_for_timeout(4200);ok('but it does not end the run',V()==15 and pg.evaluate("game.mode")=='play');pg.evaluate("()=>{game.pause(false);game.menu('menu')}");ok('and starts on the title screen',until("self.ROADV==16&&!!self.game"));pg.wait_for_timeout(1800)
    late[0]=2;publish(17);start(1250);pg.evaluate("()=>{game.start();game.S.picks=99}");n3=len(asked);pg.wait_for_timeout(4000);ok('a download that ends during a run is put away later',V()==16 and 17 not in vs() and any(q[1]=='/game.html' for q in asked),(vs(),asked));pg.evaluate("game.menu('menu')");ok('as soon as the run is over',until("self.ROADV==17&&!!self.game",12),vs());late[0]=0;pg.wait_for_timeout(1800);install(18,4);start()
    pg.evaluate("localStorage.setItem('roadsquad-app','{broken')");start();ok('a damaged list of versions does no harm',V()==18 and runs() and vs()==[],A())
    ok('no unexpected errors',not errs,errs[:5]);print('     errors from the versions broken on purpose:',len(broken),sorted(set(x[:60] for x in broken)))
    pg2=c.new_page();pg2.add_init_script("delete Object.hasOwn");pg2.goto('http://127.0.0.1:8124/index.html');pg2.wait_for_timeout(500);ok('an engine that is too old gets a message','update Android System WebView' in pg2.inner_text('body') and pg2.url.endswith('index.html'));pg2.screenshot(path=PICS+'/update-4.png');b.close()
print(score[0],'passed,',score[1],'failed')
