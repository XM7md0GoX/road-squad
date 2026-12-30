# what survives when the app is closed soon after saving? small and big things, two kinds of storage, several ways of closing
import sys
src=open('test/phone.py').read();src=src[:src.index("try:main()")];exec(src)
sh('settings put secure immersive_mode_confirmations confirmed');sh('wm size 540x1170');sh('wm density 220');time.sleep(3);online(False);adb('uninstall',PKG);say(adb('install','test/final.apk'))
DB="""(()=>{self.db=(m,k,v)=>new Promise((ok,no)=>{const r=indexedDB.open('t',1);r.onupgradeneeded=()=>r.result.createObjectStore('s');r.onerror=()=>no(r.error);r.onsuccess=()=>{const x=r.result.transaction('s',m=='put'?'readwrite':'readonly',{durability:'strict'}),q=m=='put'?x.objectStore('s').put(v,k):x.objectStore('s').get(k);x.oncomplete=()=>{r.result.close();ok(m=='put'?'saved':q.result)};x.onerror=()=>no(x.error)}})})()"""
def up():
    launch();time.sleep(3);p=Page();p.until(READY,60);p.js(DB);p.js("(()=>{if(!document.getElementById('duel').hidden)document.getElementById('dn').click();self.__stop=1})()");return p
def ask(p,k):
    a=p.js(f"(localStorage.getItem('{k}')||'').length")
    try:b=p.js(f"db('get','{k}').then(v=>(v||'').length)")
    except Exception as e:b=str(e)[-120:]
    return f'localStorage {a}, IndexedDB {b}'
p=up()
def case(n,js,close):
    global p
    try:say('   ',p.js(js))
    except Exception as e:say('   ',str(e)[-200:])
    close();time.sleep(3)
    try:p.w.close()
    except Exception:pass
    p=up();return n
kill=lambda:sh('am','force-stop',PKG)
def after(s):
    def f():time.sleep(s);kill()
    return f
def home():sh('input keyevent 3');time.sleep(1.5);kill()
def recents():sh('input keyevent 187');time.sleep(2.5);sh('input swipe 270 600 270 60 180');time.sleep(2);say('    still running:',sh('pidof',PKG) or 'no')
S="localStorage.setItem('%s','x'.repeat(%d));"
say('waiting so the first saves are done');time.sleep(5)
for name,close in(('killed at once',after(0)),('killed after 7 s',after(7)),('home screen 1.5 s, then killed',home),('swiped away from the recent apps',recents)):
    k='k'+str(abs(hash(name))%9999);case(name,"(()=>{"+S%(k,50)+f"return db('put','{k}','y'.repeat(50))"+"})()",close);say(name,'->',ask(p,k))
# a big page first, then the player's progress
case('big',"(()=>{"+S%('big',256000)+"return db('put','big','\\u2026'+'y'.repeat(255999))})()",after(7));say('big page, killed after 7 s ->',ask(p,'big'))
say(p.js("(()=>{"+S%('big2',256000)+"return db('put','big2','\\u2026'+'y'.repeat(255999))})()"));time.sleep(7);case('small after big',"(()=>{"+S%('after',50)+"return db('put','after','y'.repeat(50))})()",after(8));say('progress saved 7 s after a big page, killed 8 s later ->',ask(p,'after'),'| the big page',ask(p,'big2'))
for k in range(3):p.js("(()=>{"+S%(f'r{k}',50)+"return db('put','r%d','y'.repeat(50))})()"%k);time.sleep(8)
kill();time.sleep(2);p=up();say('three saves, 8 s apart ->',' | '.join(ask(p,f'r{k}') for k in range(3)))
say(p.js("navigator.storage&&navigator.storage.estimate?navigator.storage.estimate().then(e=>JSON.stringify(e)):'no estimate'"));say(p.errs[:5])
