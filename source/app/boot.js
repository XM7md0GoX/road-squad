// picks the game to start: the newest downloaded one, or the one that came with the app.
// everything stays inside this function, because the game is then written into this same window
onload=()=>{onload=null;const BUILT=0/*built*/,SHELL=0/*shell*/,KEY='roadsquad-app',PAGE='roadsquad-page-',SAVE='roadsquad',day=new Date().toDateString();let page=null;
 if(!Object.hasOwn){document.body.innerHTML='<p>This phone needs a newer web engine to run the game. Open the Play Store, update Android System WebView and Chrome, then start the game again.</p>';return}
 try{const L=localStorage;let a;try{a=JSON.parse(L.getItem(KEY))}catch(e){}a=a||{};a.shell=SHELL;if(location.hash)a.top=parseInt(location.hash.slice(1))||0; // the app tells how tall the strip beside the camera hole is
  a.bad=a.bad||{};
  a.list=(Array.isArray(a.list)?a.list:[]).filter(q=>{if(q.v>BUILT)return true;L.removeItem(PAGE+q.v)}).sort((x,y)=>y.v-x.v);
  for(const q of a.list){const t=L.getItem(PAGE+q.v);if(!t||t.length!=q.n)continue;
   if(q.tries>=3){a.bad[q.v]=day;q.tries=0} // three starts and it never got going: leave it for today
   if(a.bad[q.v]==day){if(a.before&&a.before.v==q.v){if(a.before.s)L.setItem(SAVE,a.before.s);delete a.before}continue}
   if(!q.ran&&!q.tries)a.before={v:q.v,s:L.getItem(SAVE)}; // the progress as it was, in case this version never starts but leaves something the older one can't read
   q.tries++;page=t;break}
  L.setItem(KEY,JSON.stringify(a))}catch(e){}
 if(page){document.open();document.write(page);document.close()}else location.replace('game.html')};
