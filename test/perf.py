# many cold starts at full size: is there always a road to see, on the title screen and in a run that starts early?
import sys
src=open('test/phone.py').read();src=src[:src.index("try:main()")];exec(src)
online(False);sh('settings put secure immersive_mode_confirmations confirmed');sh('settings put system font_scale 1.3')
HIDE="(()=>{if(!document.getElementById('duel').hidden)document.getElementById('dn').click()})()"
for k in range(12):
    if k in(0,3,6,9):adb('uninstall',PKG);f='test/bad.apk' if k<3 else 'test/final.apk';say(f,adb('install',f)[-40:])
    if k==3:say('---- so far the version with the mistake:',score[0],'passed,',score[1],'failed');score[:]=[0,0]
    if k==8:sh('wm size 720x1560');sh('wm density 280');time.sleep(3)
    sh('logcat -c');launch();time.sleep(2);p=Page();ok(f'start {k+1}: the picture comes',p.until(READY,60))
    if k%2:p.js(HIDE);p.js("game.start()");time.sleep(9);road(p,f'run-right-away-{k+1}')
    else:
        time.sleep(12);p.js(HIDE);time.sleep(1);road(p,f'title-{k+1}');p.js("game.start()");time.sleep(7);road(p,f'run-{k+1}')
    say('   ',p.js("JSON.stringify([game.clarity.level,game.clarity.trials,game.clarity.drilled,game.clarity.sick,game.clarity.part,document.getElementById('gl').width])"),p.errs[:3])
    try:p.w.close()
    except Exception:pass
    stop()
say(score[0],'passed,',score[1],'failed')
