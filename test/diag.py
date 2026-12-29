# why is the road black during a run on this phone? reads the picture back from the 3D canvas and compares it with the screen
import sys,types
src=open('test/phone.py').read();src=src[:src.index("try:main()")];exec(src)
PROBE="""(()=>{const g=document.getElementById('gl').getContext('webgl2'),e=[];const err=()=>{let x,o=[];for(let i=0;i<6&&(x=g.getError());i++)o.push(x.toString(16));return o.join('+')};const before=err();if(!g.isContextLost())game.render();const after=err(),w=g.drawingBufferWidth,h=g.drawingBufferHeight,px=[];
for(const[x,y]of[[.5,.1],[.5,.3],[.5,.5],[.5,.7],[.5,.95],[.1,.5],[.9,.5]]){const q=new Uint8Array(4);g.readPixels(w*x|0,h*y|0,1,1,g.RGBA,g.UNSIGNED_BYTE,q);px.push([...q].slice(0,3).join('/'))}
return[game.mode,'lost',g.isContextLost(),'errors before',before||'-','after',after||'-',w+'x'+h,'step',game.clarity.level,'dots',px.join(' ')].join(' ')})()"""
TRACE="""(()=>{const c=document.getElementById('gl'),g=c.getContext('webgl2'),out=[],keep={},w=g.drawingBufferWidth,h=g.drawingBufferHeight;const dot=()=>{const q=new Uint8Array(4);g.readPixels(w*.5|0,h*.5|0,1,1,g.RGBA,g.UNSIGNED_BYTE,q);return[...q].join('/')};let fb=null;
for(const f of['drawElementsInstanced','drawArraysInstanced','drawArrays','clear','bufferSubData','bindFramebuffer']){keep[f]=g[f];g[f]=function(...a){const r=keep[f].apply(g,a);if(f=='bindFramebuffer')fb=a[1];let e=g.getError();if(f!='bindFramebuffer'&&(f!='bufferSubData'||e))out.push(f+'('+a.filter(v=>typeof v=='number').join(',')+')'+(fb?' in the shadow map':' '+dot())+(e?' ERROR '+e.toString(16):''));return r}}
try{game.render()}catch(e){out.push('threw '+e)}for(const f in keep)delete g[f];return out.join('\\n')})()"""
def dark(f):
    from PIL import Image
    i=Image.open(f).convert('RGB');w,h=i.size;return[i.getpixel((int(w*x),int(h*y))) for x,y in((.5,.45),(.5,.6),(.2,.5),(.8,.7))]
def look(p,n):
    shot(n);import glob;f=sorted(glob.glob(f'{OUT}/*{n}.png'))[-1];say(n,'| screen dots',dark(f));say('   canvas',p.js(PROBE))
subprocess.run([sys.executable,'-m','pip','install','-q','pillow'])
adb('install','-r','test/new.apk');sh('settings put secure immersive_mode_confirmations confirmed');small();launch();time.sleep(4);p=Page();p.until(READY,60)
p.js("(()=>{const c=document.getElementById('gl');self.__l=[];for(const e of['webglcontextlost','webglcontextrestored'])c.addEventListener(e,()=>__l.push(e+' '+(performance.now()|0)));document.getElementById('dn').click();game.P.lv=3;game.P.up=[30,30,20];game.P.seen={slime:1,bomber:1,shield:1,bat:1,spitter:1,healer:1};game.menu('menu')})()");time.sleep(2)
say(p.js("(()=>{const g=document.getElementById('gl').getContext('webgl2');const x=g.getExtension('WEBGL_debug_renderer_info');return[g.getParameter(x.UNMASKED_RENDERER_WEBGL),g.getParameter(g.VERSION),JSON.stringify(g.getContextAttributes())].join(' | ')})()"))
look(p,'title');p.js("game.start()");p.js("game.S.picks=99")
for k in range(4):time.sleep(1);look(p,f'run-{k}')
say('TRACE of one picture in the run\n'+str(p.js(TRACE)))
say('context events',p.js("__l.join(', ')"))
# is it the way the canvas is put on the screen? the same run, with the canvas drawn through an ordinary layer
for n,css in(('opacity',"c.style.opacity=.999"),('cover',"c.style.opacity='';const d=document.createElement('div');d.id='__d';d.style.cssText='position:fixed;inset:0;background:#0001;pointer-events:none;z-index:1';document.body.append(d)"),('plain',"document.getElementById('__d').remove()"),('radius',"c.style.borderRadius='1px'"),('noradius',"c.style.borderRadius=''")):
    p.js("(()=>{const c=document.getElementById('gl');%s})()"%css);time.sleep(2);look(p,'css-'+n)
p.js("game.menu('menu')");time.sleep(2);look(p,'title-again')
p.js("(()=>{const d=new Date;game.P.look={l:2,d:game.today(),fix:1};game.detail()})()");time.sleep(2);look(p,'title-step-2')
p.js("game.start()");p.js("game.S.picks=99");time.sleep(3);look(p,'run-step-2')
say('page errors',p.errs[:10]);adb('shell','logcat -d -v time > /data/local/tmp/l.txt');adb('pull','/data/local/tmp/l.txt',OUT+'/full-log.txt')
