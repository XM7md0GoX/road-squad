/* ---- the Android app keeps the game up to date by itself: it looks for a newer version when it opens, checks that it arrived whole, and starts it from the title screen ---- */
(()=>{const V=self.ROADV,REPO='XM7md0GoX/road-squad',KEY='roadsquad-app',PAGE='roadsquad-page-',$=k=>document.getElementById(k);
 // where new versions come from. If one address is blocked or still has an old copy, the next one is tried
 const HOMES=self.ROADSRC?self.ROADSRC.split(' ').map(u=>f=>[u+f]):[f=>[`https://raw.githubusercontent.com/${REPO}/main/${f}`],f=>[`https://api.github.com/repos/${REPO}/contents/${f}`,{Accept:'application/vnd.github.raw+json'}],f=>[`https://cdn.jsdelivr.net/gh/${REPO}@main/${f}`]];
 const read=()=>{let a;try{a=JSON.parse(localStorage.getItem(KEY))}catch(e){}a=a||{};a.list=Array.isArray(a.list)?a.list:[];a.bad=a.bad||{};return a},write=a=>localStorage.setItem(KEY,JSON.stringify(a)),day=()=>new Date().toDateString();
 // a short fingerprint of the page, to notice a half or damaged download
 const mark=s=>{let a=0xdeadbeef,b=0x41c6ce57;for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);a=Math.imul(a^c,2654435761);b=Math.imul(b^c,1597334677)}a=Math.imul(a^a>>>16,2246822507)^Math.imul(b^b>>>13,3266489909);b=Math.imul(b^b>>>16,2246822507)^Math.imul(a^a>>>13,3266489909);return(b>>>0).toString(36)+'-'+(a>>>0).toString(36)};
 // no two requests have the same address, so an old stored copy is never taken for the new one
 const get=async([u,headers={}],wait)=>{const c=new AbortController,k=setTimeout(()=>c.abort(),wait);try{const r=await fetch(u+'?t='+Date.now(),{headers,signal:c.signal});if(!r.ok)throw Error(r.status);return await r.text()}finally{clearTimeout(k)}};
 let busy=false,ready=0,last=-1e9,touched=-1e9,leaving=false,apk='',words=`Game version ${V}. The app looks for a newer one each time you open it.`;
 const label=()=>apk?'Get the new app':'Check now',tell=(t,link='')=>{words=t;apk=link;if($('updn')){$('updn').textContent=t;$('upd').textContent=label()}};
 self.ROADNOTE=()=>`<h3>Updates</h3><p id="updn" role="status">${words}</p><button id="upd" class="wide">${label()}</button>`;
 // a run is never disturbed: looking, checking and storing wait until it is over or paused
 const playing=()=>self.game&&game.mode=='play'&&$('menu').hidden,rest=async()=>{while(playing())await new Promise(r=>setTimeout(r,900))};
 // the newest page and the one in use stay on the phone, everything older goes
 function store(i,t){const a=read();for(const q of a.list)if(q.v!=V&&q.v!=i.v)localStorage.removeItem(PAGE+q.v);
  localStorage.setItem(PAGE+i.v,t);a.list=[{v:i.v,n:t.length,tries:0,note:String(i.note||'').slice(0,160)},...a.list.filter(q=>q.v==V)];write(a)}
 async function from(home,asked){const i=JSON.parse(await get(home('version.json'),9000)),a=read();i.v=+i.v;if(!(i.v>0&&i.n>0&&i.h))throw Error('not a version');
  if(i.v<=V)return tell(`Game version ${V}. This is the newest one.`);
  if((i.shell||0)>(a.shell||0))return tell(`Game version ${V}. Version ${i.v} needs the new app.`,/^https:/.test(i.apk)?i.apk:`https://github.com/${REPO}`);
  if(a.bad[i.v]==day())return tell(`Game version ${V}. Version ${i.v} didn't start on this phone, so the app went back.`);
  if(!a.list.some(q=>q.v==i.v&&localStorage.getItem(PAGE+q.v)?.length==q.n)){if(asked)tell(`Downloading version ${i.v}...`);const t=await get(home('game.html'),60000);await rest();if(t.length!=i.n||mark(t)!=i.h)throw Error('not whole');store(i,t)}
  ready=i.v;tell(`Version ${i.v} is ready. It starts when you are on the title screen.`)}
 async function look(asked){if(busy||!asked&&(playing()||performance.now()-last<6e5))return;busy=true;last=performance.now();if(asked)tell('Looking for a newer version...');
  let done=false;for(const home of HOMES)try{await from(home,asked);done=true;break}catch(e){}
  if(!done){last=performance.now()-54e4;if(asked)tell("Couldn't get the update. Check your internet and try again.")} // tries again after a minute
  busy=false}
 // only from the title screen, with nothing open and no finger on it for a moment
 const idle=()=>self.game&&game.mode=='menu'&&!game.card&&!document.hidden&&['sheet','duel','loot','pick'].every(k=>$(k).hidden)&&performance.now()-touched>3000;
 function leave(){leaving=true;try{game.save();$('toast').innerHTML='Starting the new version';$('toast').hidden=false}catch(e){}setTimeout(()=>location.replace('index.html'),700)}
 addEventListener('pointerdown',()=>touched=performance.now(),true);
 addEventListener('click',e=>{if(!(e.target.closest&&e.target.closest('#upd')))return;if(apk)location.href='app:open?'+encodeURIComponent(apk);else look(true)});
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)look()});
 setInterval(()=>{if(ready>V&&!leaving&&idle())leave();else look()},800);
 // once the first picture is there, this version works. If the game stops with an error before that, the app goes back to the version before. Just being slow is no reason
 let well=0,stuck=0,slips=0;addEventListener('error',()=>slips++);const seen=setInterval(()=>{if(document.hidden||document.readyState!='complete')return;
  const g=$('gl'),fine=self.game&&g&&g.style.visibility!='hidden';if(fine){if(++well<3)return}else if(self.game&&!slips||++stuck<(self.game?20:8))return;clearInterval(seen);
  try{const a=read(),q=a.list.find(q=>q.v==V);if(!q)return;
   if(!fine){const c=g&&g.getContext('webgl2');if(g&&(!c||c.isContextLost()))return;a.bad[V]=day();q.tries=0;write(a);location.replace('index.html');return} // without 3D support every version looks like this
   const fresh=a.said!=V&&q.note;q.tries=0;q.ran=1;delete a.before;a.said=V;write(a);
   if(fresh&&game.mode=='menu'){const r=$('res'),old=r.hidden?[]:[...r.children].map(e=>e.textContent);r.hidden=false;game.note2([q.note,...old]);game.fitAll()}}catch(e){}},400);
})();
