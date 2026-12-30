# reads classes.dex back from the format's description alone (nothing shared with the assembler): checks every rule Android checks, prints the code, and follows the types through it
import struct,hashlib,zlib,sys
class Bad(Exception):pass
def need(c,m):
    if not c:raise Bad(m)
U4=lambda b,o:int.from_bytes(b[o:o+4],'little');U2=lambda b,o:int.from_bytes(b[o:o+2],'little')
def leb(b,o):
    r=s=0
    for i in range(5):
        x=b[o];o+=1;r|=(x&127)<<s;s+=7
        if x<128:
            need(not(i and x==0),'leb128 longer than needed');return r,o
    raise Bad('leb128')
def read(b,show=True):
    need(b[:8]==b'dex\n035\0','magic');need(zlib.adler32(b[12:])&0xffffffff==U4(b,8),'checksum');need(hashlib.sha1(b[32:]).digest()==b[12:32],'signature')
    need(U4(b,32)==len(b),'file size');need(U4(b,36)==0x70,'header size');need(U4(b,40)==0x12345678,'endian');need(U4(b,44)==0 and U4(b,48)==0,'link')
    map_off=U4(b,52);H={k:(U4(b,56+8*i),U4(b,60+8*i)) for i,k in enumerate(('string','type','proto','field','method','class','data'))};ds,do=H['data'];need(ds%4==0 and do%4==0 and do+ds==len(b),'data section')
    # the map: in order, each kind once, nothing overlapping, and only zero bytes in the gaps
    need(map_off%4==0 and do<=map_off<len(b),'map place');n=U4(b,map_off);mp=[(U2(b,map_off+4+12*i),U4(b,map_off+8+12*i),U4(b,map_off+12+12*i)) for i in range(n)]
    need([m[2] for m in mp]==sorted({m[2] for m in mp}),'map order');need(len({m[0] for m in mp})==n,'map repeats');need(mp[0]==(0,1,0),'map starts with the header')
    kind={1:'string',2:'type',3:'proto',4:'field',5:'method',6:'class'};wid={1:4,2:4,3:12,4:8,5:8,6:32};got={}
    for t,c,o in mp:
        got[t]=(c,o)
        if t in kind:need(H[kind[t]]==(c,o),f'{kind[t]} table differs from the map')
    for t in kind:need((t in got)==(H[kind[t]][0]>0),f'{kind[t]} missing from the map')
    need(got.get(0x1000)==(1,map_off),'map lists itself')
    pos=0x70
    for t in range(1,7):
        if t in got:need(got[t][1]==pos,f'table {t} place');pos+=got[t][0]*wid[t]
    need(pos==do,'data follows the tables');used=[]
    # strings
    S=[]
    for i in range(H['string'][0]):
        o=U4(b,H['string'][1]+4*i);l,q=leb(b,o);e=b.index(0,q);s=b[q:e].decode('ascii');need(len(s)==l,'string length');S.append(s);used.append((o,e+1,0x2002))
    need(all([ord(c) for c in x]<[ord(c) for c in y] for x,y in zip(S,S[1:])),'string order')
    T=[];last=-1
    for i in range(H['type'][0]):
        k=U4(b,H['type'][1]+4*i);need(k>last,'type order');last=k;d=S[k];need(d in('V','Z','B','S','C','I','J','F','D') or d[0]=='L' and d[-1]==';' and all(p and p.replace('$','').replace('_','').isalnum() for p in d[1:-1].split('/')),'type name '+d);T.append(d)
    lists={};P=[];lk=None
    for i in range(H['proto'][0]):
        sh,r,po=(U4(b,H['proto'][1]+12*i+4*j) for j in range(3));ps=[]
        if po:
            need(po%4==0,'list place');c=U4(b,po);need(c>0,'empty list');ps=[U2(b,po+4+2*j) for j in range(c)]
            if po not in lists:lists[po]=1;used.append((po,po+4+2*c,0x1001))
        k=(r,ps);need(lk is None or k>lk,'proto order');lk=k;ch=lambda t:t if len(t)==1 else 'L';need(S[sh]==ch(T[r])+''.join(ch(T[x]) for x in ps),'shorty');need('V' not in [T[x] for x in ps],'void parameter');P.append((T[r],[T[x] for x in ps]))
    Fd=[];lk=None
    for i in range(H['field'][0]):
        o=H['field'][1]+8*i;k=(U2(b,o),U4(b,o+4),U2(b,o+2));need(lk is None or k>lk,'field order');lk=k;Fd.append((T[k[0]],S[k[1]],T[k[2]]))
    Me=[];lk=None
    for i in range(H['method'][0]):
        o=H['method'][1]+8*i;k=(U2(b,o),U4(b,o+4),U2(b,o+2));need(lk is None or k>lk,'method order');lk=k;nm=S[k[1]];need(nm=='<init>' or nm.isidentifier(),'method name');Me.append((T[k[0]],nm)+tuple(P[k[2]]));need(nm!='<init>' or P[k[2]][0]=='V','constructor returns nothing')
    out=[];seen=set()
    for i in range(H['class'][0]):
        ci,fl,su,itf,src,an,cd,sv=(U4(b,H['class'][1]+32*i+4*j) for j in range(8));name=T[ci];need(name not in seen,'class twice');need(su<len(T) and (T[su] in seen or not T[su].startswith('Lcom/roadsquad')),'superclass first');seen.add(name);need(itf==0 and an==0 and sv==0 and src==0xffffffff,'unused parts');need(fl&~0x1==0 and fl&1,'class flags')
        o=cd;c=[]
        for _ in range(4):x,o=leb(b,o);c.append(x)
        need(c[0]==0,'no static fields');k=0
        for j in range(c[1]):
            d,o=leb(b,o);f,o=leb(b,o);k+=d;need(j==0 or d>0,'field order in class');need(Fd[k][0]==name and f in(1,2,4,0x10,0x12),'field');out.append((name,'field',Fd[k],f))
        direct=set()
        for part,m in(('direct',c[2]),('virtual',c[3])):
            k=0
            for j in range(m):
                d,o=leb(b,o);f,o=leb(b,o);co,o=leb(b,o);k+=d;need(j==0 or d>0,'method order in class');q=Me[k];need(q[0]==name,'method of another class');need(bin(f&7).count('1')<=1,'one access level')
                if part=='direct':direct.add(k);need(q[1]!='<init>' or f&0x10000,'constructor flag');need(q[1]=='<init>' or f&0xa,'direct method kind')
                else:need(k not in direct and not f&0x1000a,'virtual method kind')
                need(co%4==0 and got[0x2001][1]<=co,'code place');regs,ins,outs,tr=struct.unpack_from('<4H',b,co);dbg,sz=struct.unpack_from('<2I',b,co+8);need(tr==0 and dbg==0,'no handlers');words=struct.unpack_from(f'<{sz}H',b,co+16);used.append((co,co+16+2*sz,0x2001));need(ins==1+len(q[3]) and ins<=regs,'argument registers')
                code=dis(words,S,T,Fd,Me);mo=max([len(x[2]) for x in code.values() if x[1].startswith('invoke')],default=0);need(outs==mo,'outgoing registers');flow(name,T[su],q,regs,ins,code,Fd);out.append((name,part,q,f,regs,ins,outs,code))
        used.append((cd,o,0x2000))
    used.append((map_off,map_off+4+12*n,0x1000));used.sort();p=do
    for x,y,t in used:need(x>=p,'overlap');need(not any(b[p:x]) and x-p<4,'gap');p=y
    need(not any(b[p:]) and len(b)-p<4,'end');cnt={}
    first={}
    for x,y,t in used:cnt[t]=cnt.get(t,0)+1;first.setdefault(t,x)
    for t in cnt:need(got[t]==(cnt[t],first[t]),f'map entry {t:#x}')
    if show:
        for x in out:
            if x[1]=='field':print(f'{x[0]} field {x[2][1]} {x[2][2]} flags {x[3]:#x}')
            else:
                print(f'{x[0]} {x[1]} {x[2][1]}({"".join(x[2][3])}){x[2][2]} flags {x[3]:#x} registers {x[4]} in {x[5]} out {x[6]}')
                for a,i in sorted(x[7].items()):print(f'   {a:3d} {i[1]} {" ".join(map(str,i[2:]))}')
    return out
def dis(w,S,T,F,M):
    code={};i=0
    while i<len(w):
        op=w[i]&255;hi=w[i]>>8;A=hi&15;B=hi>>4;s16=lambda v:v-65536 if v>32767 else v
        if op in range(0x6e,0x73):
            c=hi>>4;g=hi&15;r=[w[i+2]&15,w[i+2]>>4&15,w[i+2]>>8&15,w[i+2]>>12,g];need(not any(r[c:]),'unused registers are zero');code[i]=(3,['invoke-virtual','invoke-super','invoke-direct','invoke-static','invoke-interface'][op-0x6e],r[:c],M[w[i+1]])
        elif op==0x0e:need(hi==0,'return-void');code[i]=(1,'return-void')
        elif op in(0x0f,0x0a,0x0c):code[i]=(1,{15:'return',10:'move-result',12:'move-result-object'}[op],hi)
        elif op==0x12:code[i]=(1,'const',A,B-16 if B>7 else B)
        elif op==0x13:code[i]=(2,'const',hi,s16(w[i+1]))
        elif op==0x14:code[i]=(3,'const',hi,(w[i+1]|w[i+2]<<16)-(1<<32 if w[i+2]>32767 else 0))
        elif op==0x1a:code[i]=(2,'const-string',hi,S[w[i+1]])
        elif op==0x22:code[i]=(2,'new-instance',hi,T[w[i+1]])
        elif op==0x60:code[i]=(2,'sget',hi,F[w[i+1]]);need(F[w[i+1]][2]=='I','sget reads a number')
        elif op==0x59:code[i]=(2,'iput',A,B,F[w[i+1]]);need(F[w[i+1]][2]=='I','iput writes a number')
        elif op==0x34:code[i]=(2,'if-lt',A,B,i+s16(w[i+1]))
        elif op in(0x54,0x5b):code[i]=(2,'iget-object' if op==0x54 else 'iput-object',A,B,F[w[i+1]])
        elif op in(0x38,0x39):code[i]=(2,'if-eqz' if op==0x38 else 'if-nez',hi,i+s16(w[i+1]))
        else:raise Bad(f'instruction {op:#x} at {i}')
        i+=code[i][0]
    need(i==len(w),'code length');return code
# what each class may stand in for
UP={'Landroid/app/Activity;':['Landroid/content/Context;'],'Landroid/webkit/WebView;':['Landroid/view/View;'],'Ljava/lang/String;':['Ljava/lang/CharSequence;','Ljava/lang/Object;'],'Lcom/roadsquad/game/Main;':['Landroid/app/Activity;','Landroid/content/Context;'],'Lcom/roadsquad/game/Links;':['Landroid/webkit/WebViewClient;']}
IFACE=['Landroid/view/WindowManager;']
def fits(have,want):
    if want in 'ZBSCI':return have in(want,'int','zero') or have=='Z' and want=='I'
    return have in(want,'zero') or want in UP.get(have,[])
def flow(cls,sup,q,regs,ins,code,F):
    st=[None]*regs;args=[cls]+q[3]
    if q[1]=='<init>':args[0]='raw this'
    st[regs-ins:]=args;todo=[(0,tuple(st),None)];done={}
    while todo:
        i,s,res=todo.pop();need(i in code,f'{q[1]}: runs into the middle at {i}')
        if i in done:
            m=tuple(x if x==y else ('int' if {x,y}<={'int','zero','Z','I'} else None) for x,y in zip(done[i],s))
            if m==done[i]:continue
            s=m
        done[i]=s;r=list(s);n,op,*a=code[i];nx=i+n;at=f'{q[1]} {i} {op}'
        if op.startswith('move-result'):need(res and (res[0] in'L[')==(op!='move-result') and res!='V',at+' without a result');r[a[0]]=res;todo.append((nx,tuple(r),None));continue
        if op=='return-void':need(q[2]=='V',at);need(s[regs-ins]!='raw this',at+' before super()');continue
        if op=='return':need(q[2]!='V' and fits(r[a[0]],q[2]),at);continue
        new=None
        if op=='const':r[a[0]]='zero' if a[1]==0 else 'int'
        elif op=='const-string':r[a[0]]='Ljava/lang/String;'
        elif op=='new-instance':r[a[0]]='raw '+a[1]
        elif op.startswith('invoke'):
            rs,m=a;have=[r[x] for x in rs];want=list(m[3])
            if op!='invoke-static':
                me=have.pop(0);first=rs[0]
                if m[1]=='<init>':
                    need(op=='invoke-direct' and (me=='raw '+m[0] or me=='raw this' and m[0]==sup),at+f' {me} {m}')
                    r=[(cls if me=='raw this' else m[0]) if x==me else x for x in r]
                elif op=='invoke-super':need(me==cls and m[0]==sup,at)
                else:need(op==('invoke-interface' if m[0] in IFACE else 'invoke-virtual') and fits(me,m[0]),at+f' {me} {m}')
            need(len(have)==len(want),at)
            for h,wt in zip(have,want):need(h is not None and (h=='zero' or fits(h,wt)),at+f' gives {h} for {wt}')
            todo.append((nx,tuple(r),m[2]));continue
        elif op=='iget-object':need(fits(r[a[1]],a[2][0]),at);r[a[0]]=a[2][2]
        elif op=='iput-object':need(fits(r[a[0]],a[2][2]) and fits(r[a[1]],a[2][0]),at+f' {r[a[0]]} {r[a[1]]}')
        elif op=='sget':r[a[0]]='I'
        elif op=='iput':need(fits(r[a[0]],'I') and fits(r[a[1]],a[2][0]),at+f' {r[a[0]]} {r[a[1]]}')
        elif op=='if-lt':need(fits(r[a[0]],'I') and fits(r[a[1]],'I'),at);todo.append((a[2],tuple(r),None))
        elif op in('if-eqz','if-nez'):need(r[a[0]] is not None and not str(r[a[0]]).startswith('raw'),at);todo.append((a[1],tuple(r),None))
        todo.append((nx,tuple(r),None))
    need(set(done)==set(code),f'{q[1]}: code that is never reached {sorted(set(code)-set(done))}')
if __name__=='__main__':
    b=open(sys.argv[1] if len(sys.argv)>1 else 'classes.dex','rb').read();read(b);print('every check passed',len(b),'bytes')
