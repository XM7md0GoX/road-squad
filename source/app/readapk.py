# opens the finished app the way a phone does, from the format descriptions alone (shares nothing with the builder)
import sys,struct,zlib,hashlib,io
from readdex import read as readdex,need,U2,U4
from cryptography import x509;from cryptography.hazmat.primitives import hashes,serialization as se;from cryptography.hazmat.primitives.asymmetric import padding
U8=lambda b,o:int.from_bytes(b[o:o+8],'little')
b=open(sys.argv[1],'rb').read()
# ---- zip: end record, central list, local headers
e=len(b)-22;need(b[e:e+4]==b'PK\5\6' and U2(b,e+20)==0,'end record at the very end');n,cs,co=U2(b,e+10),U4(b,e+12),U4(b,e+16);need(co+cs==e,'central list touches the end record')
F={};o=co;spans=[]
for i in range(n):
    need(b[o:o+4]==b'PK\1\2','central entry');fl,m,t,d=(U2(b,o+k) for k in(8,10,12,14));crc,c,u=(U4(b,o+k) for k in(16,20,24));nl,xl,kl=(U2(b,o+k) for k in(28,30,32));lo=U4(b,o+42);name=b[o+46:o+46+nl].decode();need(U2(b,o+34)==0 and fl==0 and m in(0,8),name)
    need(b[lo:lo+4]==b'PK\3\4','local entry');need((U2(b,lo+6),U2(b,lo+8),U4(b,lo+14),U4(b,lo+18),U4(b,lo+22))==(fl,m,crc,c,u),name+' local copy differs');ln,lx=U2(b,lo+26),U2(b,lo+28);need(b[lo+30:lo+30+ln].decode()==name,'name')
    s=lo+30+ln+lx;raw=b[s:s+c];data=zlib.decompress(raw,-15) if m else raw;need(len(data)==u and zlib.crc32(data)==crc,name+' content');need(name not in F and '..' not in name and name[0]!='/','name twice');F[name]=data;spans.append((lo,s+c));o+=46+nl+xl+kl
    if m==0:need(s%4==0,name+' not on a 4-byte step')
    if name=='resources.arsc':need(m==0,'the table must not be compressed')
need(o==e,'central list length');spans.sort();need(spans[0][0]==0 and all(x[1]==y[0] for x,y in zip(spans,spans[1:])),'gaps between files')
# ---- signature
need(b[co-16:co]==b'APK Sig Block 42','signing block');size=U8(b,co-24);so=co-size-8;need(U8(b,so)==size,'both sizes');need(spans[-1][1]==so,'block follows the files');p=so+8;V=None
while p<co-24:
    l=U8(b,p);need(4<=l<=co-24-p-8,'pair length')
    if U4(b,p+8)==0x7109871a and V is None:V=b[p+12:p+8+l]
    p+=8+l
need(p==co-24 and V,'pairs')
class R:
    def __init__(s,b):s.b,s.p=b,0
    def u4(s):v=U4(s.b,s.p);s.p+=4;return v
    def part(s):l=s.u4();need(s.p+l<=len(s.b),'length');v=s.b[s.p:s.p+l];s.p+=l;return v
    more=property(lambda s:s.p<len(s.b))
q=R(V);sg=R(q.part());need(not q.more,'after the signers');signers=0
while sg.more:
    x=R(sg.part());sd=x.part();si=R(x.part());pub=x.part();need(not x.more,'signer');signers+=1;sigs=[]
    while si.more:y=R(si.part());a=y.u4();sigs.append((a,y.part()))
    key=se.load_der_public_key(pub);need([a for a,_ in sigs]==[0x0103],'method');key.verify(sigs[0][1],sd,padding.PKCS1v15(),hashes.SHA256())
    d=R(sd);dg=R(d.part());ce=R(d.part());at=R(d.part());ds=[]
    while dg.more:y=R(dg.part());a=y.u4();ds.append((a,y.part()))
    need([a for a,_ in ds]==[a for a,_ in sigs],'same methods in both lists');cert=x509.load_der_x509_certificate(ce.part());need(cert.public_key().public_bytes(se.Encoding.DER,se.PublicFormat.SubjectPublicKeyInfo)==pub,'certificate belongs to the key')
    en=bytearray(b[e:]);en[16:20]=so.to_bytes(4,'little');H=[]
    for sec in(b[:so],b[co:e],bytes(en)):
        for i in range(0,len(sec),1048576):c=sec[i:i+1048576];H.append(hashlib.sha256(b'\xa5'+len(c).to_bytes(4,'little')+c).digest())
    need(hashlib.sha256(b'\x5a'+len(H).to_bytes(4,'little')+b''.join(H)).digest()==ds[0][1],'contents changed after signing');print('signed by',cert.subject.rfc4514_string(),'until',cert.not_valid_after_utc.date(),'key',key.key_size,'bits, SHA-256 of certificate',hashlib.sha256(cert.public_bytes(se.Encoding.DER)).hexdigest()[:16])
need(signers==1,'one signer')
# ---- string pools, binary XML, resource table
def pool(b,o):
    need(U2(b,o)==1 and U2(b,o+2)==28,'string pool');sz,n,st,fl,ss=(U4(b,o+k) for k in(4,8,12,16,20));need(st==0 and fl==0 and sz%4==0,'pool kind');out=[]
    for i in range(n):
        q=o+ss+U4(b,o+28+4*i);l=U2(b,q);need(l<0x8000,'long string');need(U2(b,q+2+2*l)==0 and q+4+2*l<=o+sz,'string end');out.append(b[q+2:q+2+2*l].decode('utf-16-le'))
    return out,sz
def xml(b):
    need(U2(b,0)==3 and U2(b,2)==8 and U4(b,4)==len(b),'xml size');S,sz=pool(b,8);o=8+sz;need(U2(b,o)==0x180 and U2(b,o+2)==8,'attribute numbers');n=(U4(b,o+4)-8)//4;ids=[U4(b,o+8+4*i) for i in range(n)];o+=U4(b,o+4);stack=[];root=None;ns={}
    while o<len(b):
        t,hs,z=U2(b,o),U2(b,o+2),U4(b,o+4);need(hs==16 and z%4==0 and o+z<=len(b),'node');x=o+16
        if t==0x100:ns[S[U4(b,x+4)]]=S[U4(b,x)]
        elif t==0x101:need(not stack,'namespace closes last')
        elif t==0x102:
            need(U4(b,x)==0xffffffff and U2(b,x+8)==20 and U2(b,x+10)==20,'element');c=U2(b,x+12);need(z==36+20*c,'element size');at=[];last=-1
            for i in range(c):
                a=x+20+20*i;nsi,nm,raw=(U4(b,a+k) for k in(0,4,8));need(U2(b,a+12)==8 and b[a+14]==0,'value');ty,v=b[a+15],U4(b,a+16);rid=ids[nm] if nm<n else None
                if nsi!=0xffffffff:need(S[nsi]=='http://schemas.android.com/apk/res/android' and S[nsi] in ns and rid,'android attribute without a number');need(rid>last,'attributes out of order');last=rid
                else:last=1<<33
                if ty==3:need(raw==v,'text');v=S[v]
                at.append((S[nm],rid,ty,v))
            el=(S[U4(b,x+4)],at,[]);(stack[-1][2].append(el) if stack else None);root=root or el;stack.append(el)
        elif t==0x103:need(S[U4(b,x+4)]==stack.pop()[0],'closing tag')
        else:need(0,'node kind')
        o+=z
    need(o==len(b) and not stack,'end of xml');return root
def show(n,d=0):
    print('  '*d+n[0],' '.join(f'{k}={v if t==3 else ("true" if v else "false") if t==0x12 else ("@" if t==1 else "")+(hex(v) if t in(1,0x11) else str(v))!s}' for k,i,t,v in n[1]))
    for c in n[2]:show(c,d+1)
M=xml(F['AndroidManifest.xml']);show(M);need(M[0]=='manifest','root')
known={'theme':0x01010000,'label':0x01010001,'icon':0x01010002,'name':0x01010003,'exported':0x01010010,'launchMode':0x0101001d,'screenOrientation':0x0101001e,'configChanges':0x0101001f,'drawable':0x01010199,'minSdkVersion':0x0101020c,'versionCode':0x0101021b,'versionName':0x0101021c,'targetSdkVersion':0x01010270,'allowBackup':0x01010280,'glEsVersion':0x01010281,'required':0x0101028e,'hardwareAccelerated':0x010102d3}
def walk(n):
    yield n
    for c in n[2]:yield from walk(c)
for f in('AndroidManifest.xml','res/ic.xml'):
    for n_ in walk(xml(F[f])):
        for k,i,t,v in n_[1]:need(i is None and k=='package' or known.get(k)==i,'number of '+k)
T=F['resources.arsc'];need(U2(T,0)==2 and U2(T,2)==12 and U4(T,4)==len(T) and U4(T,8)==1,'table');files,sz=pool(T,12);o=12+sz;need(U2(T,o)==0x200 and U2(T,o+2)==288 and o+U4(T,o+4)==len(T) and U4(T,o+8)==0x7f,'package');pn=T[o+12:o+268].decode('utf-16-le').rstrip('\0');types,tz=pool(T,o+U4(T,o+268));keys,kz=pool(T,o+U4(T,o+276));need(U4(T,o+268)==288 and U4(T,o+276)==288+tz,'pool places');p=o+288+tz+kz;res={}
while p<len(T):
    t,hs,z=U2(T,p),U2(T,p+2),U4(T,p+4);need(T[p+8]==1,'type number');k=U4(T,p+12)
    if t==0x202:need(hs==16 and z==16+4*k and k==len(keys),'spec');print('  changes with',[hex(U4(T,p+16+4*i)) for i in range(k)])
    else:
        need(t==0x201 and hs==84 and U4(T,p+20)==64,'type');st=U4(T,p+16);dens,sdk=U2(T,p+20+14),U2(T,p+20+24);need(not any(T[p+20+4:p+20+14]) and not any(T[p+20+16:p+20+24]) and not any(T[p+20+26:p+20+64]),'other settings');need(st==hs+4*k,'entries place')
        for i in range(k):
            v=U4(T,p+hs+4*i)
            if v==0xffffffff:continue
            q=p+st+v;need(q+16<=p+z and U2(T,q)==8 and U2(T,q+2)==0 and U4(T,q+4)==i and U2(T,q+8)==8 and T[q+11]==3,'entry');f=files[U4(T,q+12)];need(f in F,'missing file '+f);res.setdefault(0x7f010000+i,[]).append((dens,sdk,f))
    p+=z
need(p==len(T),'end of table')
for i,v in res.items():print(' ',hex(i),types[0]+'/'+keys[i&255],v)
app=[c for c in M[2] if c[0]=='application'][0];A={k:v for k,_,_,v in app[1]};act=app[2][0];need(A['icon'] in res and pn==dict((k,v) for k,_,_,v in M[1])['package'],'icon and package')
for k,_,t,v in [x for c in xml(F['res/ic.xml'])[2] for x in c[1]]:need(t==1 and v in res,'icon layers')
from PIL import Image
for f,s in(('res/ic.png',192),('res/ic_back.png',432),('res/ic_front.png',432)):need(Image.open(io.BytesIO(F[f])).size==(s,s),f)
C=readdex(F['classes.dex'],False);names={x[0] for x in C};a=dict((k,v) for k,_,_,v in act[1]);need('L'+a['name'].replace('.','/')+';' in names,'the window named in the manifest exists')
strs=[i[3] for x in C if x[1]!='field' for i in x[7].values() if i[1]=='const-string'];need('file:///android_asset/index.html#' in strs and 'assets/index.html' in F and b"location.replace('game.html')" in F['assets/index.html'] and 'assets/game.html' in F,'the pages it opens are inside');print('every check passed:',len(b),'bytes,',len(F),'files')
