# what the Android app does: one full-screen window showing the game that is packed inside it
from dex import *
PKG='Lcom/roadsquad/game/';MAIN=PKG+'Main;';LINKS=PKG+'Links;'
ACT='Landroid/app/Activity;';WV='Landroid/webkit/WebView;';WS='Landroid/webkit/WebSettings;';WC='Landroid/webkit/WebViewClient;';WIN='Landroid/view/Window;';VIEW='Landroid/view/View;';INT='Landroid/content/Intent;';STR='Ljava/lang/String;';BUN='Landroid/os/Bundle;';CTX='Landroid/content/Context;';URI='Landroid/net/Uri;';CS='Ljava/lang/CharSequence;';OBJ='Ljava/lang/Object;';VC='Landroid/webkit/ValueCallback;';GONE='Landroid/webkit/RenderProcessGoneDetail;'
w=F(MAIN,'w',WV);a=F(LINKS,'a',ACT)
LP='Landroid/view/WindowManager$LayoutParams;';WM='Landroid/view/WindowManager;';DSP='Landroid/view/Display;';CUT='Landroid/view/DisplayCutout;';SDK=F('Landroid/os/Build$VERSION;','SDK_INT','I');HOLE=F(LP,'layoutInDisplayCutoutMode','I')
v=lambda m,*r:('invoke-virtual',list(r),m)
main=Class(MAIN,ACT,0x1,[(w,0x2)],
 [(M(MAIN,'<init>','V'),0x10001,Code(1,1,[('invoke-direct',[0],M(ACT,'<init>','V')),('return-void',)]))],
 [(M(MAIN,'onCreate','V',BUN),0x4,Code(7,2,[ # v5 = this, v6 = the saved state
   ('invoke-super',[5,6],M(ACT,'onCreate','V',BUN)),
   ('new-instance',0,WV),('invoke-direct',[0,5],M(WV,'<init>','V',CTX)),('iput-object',0,5,w),
   v(M(WV,'getSettings',WS),0),('move-result-object',1),('const/4',2,1),('const/4',3,0),
   v(M(WS,'setJavaScriptEnabled','V','Z'),1,2),
   v(M(WS,'setDomStorageEnabled','V','Z'),1,2),             # keeps the player's progress
   v(M(WS,'setMediaPlaybackRequiresUserGesture','V','Z'),1,3),
   ('new-instance',4,LINKS),('invoke-direct',[4,5],M(LINKS,'<init>','V',ACT)),v(M(WV,'setWebViewClient','V',WC),0,4),
   ('const',4,0xff2f9fe8),v(M(WV,'setBackgroundColor','V','I'),0,4),
   ('const/4',4,2),v(M(WV,'setOverScrollMode','V','I'),0,4),
   v(M(WV,'setVerticalScrollBarEnabled','V','Z'),0,3),v(M(WV,'setHorizontalScrollBarEnabled','V','Z'),0,3),
   v(M(MAIN,'setContentView','V',VIEW),5,0),
   v(M(MAIN,'getWindow',WIN),5),('move-result-object',4),('const/16',1,128),v(M(WIN,'addFlags','V','I'),4,1), # the screen stays on
   # Android 10 and newer: use the screen beside the camera hole too, and tell the page how tall that strip is
   ('const/4',3,0),('sget',1,SDK),('const/16',2,29),('if-lt',1,2,'open'),
   v(M(MAIN,'getWindow',WIN),5),('move-result-object',1),v(M(WIN,'getAttributes',LP),1),('move-result-object',2),('const/4',4,1),('iput',4,2,HOLE),v(M(WIN,'setAttributes','V',LP),1,2),
   v(M(MAIN,'getWindowManager',WM),5),('move-result-object',1),('invoke-interface',[1],M(WM,'getDefaultDisplay',DSP)),('move-result-object',1),v(M(DSP,'getCutout',CUT),1),('move-result-object',1),('if-eqz',1,'open'),
   v(M(CUT,'getSafeInsetTop','I'),1),('move-result',3),
   'open:',('invoke-static',[3],M(STR,'valueOf',STR,'I')),('move-result-object',3),('const-string',4,'file:///android_asset/index.html#'),v(M(STR,'concat',STR,STR),4,3),('move-result-object',4),v(M(WV,'loadUrl','V',STR),0,4),
   ('return-void',)])),
  (M(MAIN,'onPause','V'),0x4,Code(2,1,[('invoke-super',[1],M(ACT,'onPause','V')),('iget-object',0,1,w),v(M(WV,'onPause','V'),0),('return-void',)])),
  (M(MAIN,'onResume','V'),0x4,Code(2,1,[('invoke-super',[1],M(ACT,'onResume','V')),('iget-object',0,1,w),v(M(WV,'onResume','V'),0),('return-void',)])),
  (M(MAIN,'onWindowFocusChanged','V','Z'),0x1,Code(4,2,[('invoke-super',[2,3],M(ACT,'onWindowFocusChanged','V','Z')),('if-eqz',3,'end'), # v2 = this, v3 = has focus
   v(M(MAIN,'getWindow',WIN),2),('move-result-object',0),v(M(WIN,'getDecorView',VIEW),0),('move-result-object',0),('const/16',1,0x1706),v(M(VIEW,'setSystemUiVisibility','V','I'),0,1),'end:',('return-void',)])), # hides the system bars; a swipe brings them back
  (M(MAIN,'onBackPressed','V'),0x1,Code(4,1,[('iget-object',0,3,w),('const-string',1,'appBack()'),('const/4',2,0),v(M(WV,'evaluateJavascript','V',STR,VC),0,1,2),('return-void',)]))])
links=Class(LINKS,WC,0x1,[(a,0x2)],
 [(M(LINKS,'<init>','V',ACT),0x10001,Code(2,2,[('invoke-direct',[0],M(WC,'<init>','V')),('iput-object',1,0,a),('return-void',)]))],
 [(M(LINKS,'shouldOverrideUrlLoading','Z',WV,STR),0x1,Code(6,3,[ # v3 = this, v4 = the page, v5 = the address
   ('const-string',0,'app:exit'),v(M(STR,'equals','Z',OBJ),5,0),('move-result',1),('if-eqz',1,'share'),
   ('iget-object',0,3,a),('const/4',1,1),v(M(ACT,'moveTaskToBack','Z','Z'),0,1),('return',1),
   'share:',('const-string',0,'app:share?'),v(M(STR,'startsWith','Z',STR),5,0),('move-result',1),('if-eqz',1,'open'),
   ('const/16',0,10),v(M(STR,'substring',STR,'I'),5,0),('move-result-object',0),('invoke-static',[0],M(URI,'decode',STR,STR)),('move-result-object',0),
   ('new-instance',1,INT),('const-string',2,'android.intent.action.SEND'),('invoke-direct',[1,2],M(INT,'<init>','V',STR)),
   ('const-string',2,'text/plain'),v(M(INT,'setType',INT,STR),1,2),
   ('const-string',2,'android.intent.extra.TEXT'),v(M(INT,'putExtra',INT,STR,STR),1,2,0),
   ('const/4',2,0),('invoke-static',[1,2],M(INT,'createChooser',INT,INT,CS)),('move-result-object',1),
   ('iget-object',0,3,a),v(M(ACT,'startActivity','V',INT),0,1),('const/4',0,1),('return',0),
   'open:',('const-string',0,'app:open?https'),v(M(STR,'startsWith','Z',STR),5,0),('move-result',1),('if-eqz',1,'other'), # a page in the browser, such as a newer app to download
   ('const/16',0,9),v(M(STR,'substring',STR,'I'),5,0),('move-result-object',0),('invoke-static',[0],M(URI,'decode',STR,STR)),('move-result-object',0),('invoke-static',[0],M(URI,'parse',URI,STR)),('move-result-object',0),
   ('new-instance',1,INT),('const-string',2,'android.intent.action.VIEW'),('invoke-direct',[1,2,0],M(INT,'<init>','V',STR,URI)),
   ('iget-object',0,3,a),v(M(ACT,'startActivity','V',INT),0,1),('const/4',0,1),('return',0),
   'other:',('const-string',0,'file:'),v(M(STR,'startsWith','Z',STR),5,0),('move-result',0),('if-eqz',0,'stay'),('const/4',0,0),('return',0),
   'stay:',('const/4',0,1),('return',0)])), # nothing else may replace the game
  (M(LINKS,'onRenderProcessGone','Z',WV,GONE),0x1,Code(4,3,[('iget-object',0,1,a),v(M(ACT,'recreate','V'),0),('const/4',0,1),('return',0)]))]) # if the page's engine is shut down, start it again; the run is offered back
def classes_dex():return build([main,links])
if __name__=='__main__':
    d=classes_dex();open('classes.dex','wb').write(d);print(len(d),'bytes')
