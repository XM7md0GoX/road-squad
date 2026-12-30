# a small assembler for Android's classes.dex, following source.android.com/docs/core/dalvik/dex-format (version 035)
import struct,hashlib,zlib
def uleb(v):
    o=bytearray()
    while True:
        b=v&0x7f;v>>=7
        if v:o.append(b|0x80)
        else:o.append(b);return bytes(o)
SHORT=lambda t:t if t in'VZBSCIJFD' else 'L'
WIDE='JD'
class M: # a method: class, name, return type, parameter types
    def __init__(s,c,n,r,*p):s.c,s.n,s.r,s.p=c,n,r,tuple(p)
    key=property(lambda s:(s.c,s.n,s.r,s.p))
class F:
    def __init__(s,c,n,t):s.c,s.n,s.t=c,n,t
    key=property(lambda s:(s.c,s.n,s.t))
class Code: # regs: all registers; the parameters (with 'this' first) sit in the last ones. ops: tuples, or 'label:' strings
    def __init__(s,regs,ins,ops):s.regs,s.ins,s.ops=regs,ins,ops
class Class:
    def __init__(s,name,sup,flags,fields,direct,virtual):s.name,s.sup,s.flags,s.fields,s.direct,s.virtual=name,sup,flags,fields,direct,virtual
INV={'invoke-virtual':0x6e,'invoke-super':0x6f,'invoke-direct':0x70,'invoke-static':0x71,'invoke-interface':0x72}
SIZE={'return-void':1,'return':1,'move-result':1,'move-result-object':1,'const/4':1,'const/16':2,'const':3,'const-string':2,'new-instance':2,'iget-object':2,'iput-object':2,'if-eqz':2,'if-nez':2,'goto':1,'sget':2,'iput':2,'if-lt':2}
def build(classes):
    S,T,P,Fi,Me=set(),set(),set(),set(),set()
    def typ(t):S.add(t);T.add(t)
    def proto(r,p):typ(r);[typ(x) for x in p];S.add(SHORT(r)+''.join(map(SHORT,p)));P.add((r,tuple(p)))
    def meth(m):typ(m.c);S.add(m.n);proto(m.r,m.p);Me.add(m.key)
    def fld(f):typ(f.c);typ(f.t);S.add(f.n);Fi.add(f.key)
    for c in classes:
        typ(c.name);typ(c.sup);[fld(f) for f,_ in c.fields]
        for m,_,code in c.direct+c.virtual:
            meth(m)
            for op in code.ops:
                if isinstance(op,str):continue
                for a in op[1:]:
                    if isinstance(a,M):meth(a)
                    elif isinstance(a,F):fld(a)
                if op[0]=='const-string':S.add(op[2])
                if op[0]=='new-instance':typ(op[2])
    strs=sorted(S,key=lambda s:[ord(c) for c in s]);assert all(ord(c)<0x80 and c!='\0' for s in strs for c in s) # plain ASCII only, so MUTF-8 equals the text
    si={s:i for i,s in enumerate(strs)};types=sorted(T,key=si.get);ti={t:i for i,t in enumerate(types)}
    protos=sorted(P,key=lambda p:(ti[p[0]],[ti[x] for x in p[1]]));pi={p:i for i,p in enumerate(protos)}
    fields=sorted(Fi,key=lambda f:(ti[f[0]],si[f[1]],ti[f[2]]));fi={f:i for i,f in enumerate(fields)}
    meths=sorted(Me,key=lambda m:(ti[m[0]],si[m[1]],pi[m[2],m[3]]));mi={m:i for i,m in enumerate(meths)}
    def assemble(code):
        at,pos={},0
        for op in code.ops:
            if isinstance(op,str):at[op[:-1]]=pos
            else:pos+=3 if op[0] in INV else SIZE[op[0]]
        w,outs=[],0
        for op in code.ops:
            if isinstance(op,str):continue
            n,here=op[0],len(w);reg=lambda r,lim:(_ for _ in()).throw(ValueError(r)) if not 0<=r<min(lim,code.regs) else r
            if n in INV:
                rs,m=op[1],op[2];need=sum(2 if p in WIDE else 1 for p in m.p)+(n!='invoke-static');assert len(rs)==need and len(rs)<=5,(m.key,rs);[reg(r,16) for r in rs];outs=max(outs,len(rs))
                a=rs+[0]*(5-len(rs));w+=[len(rs)<<12|a[4]<<8|INV[n],mi[m.key],a[3]<<12|a[2]<<8|a[1]<<4|a[0]]
            elif n=='return-void':w.append(0x0e)
            elif n in('return','move-result','move-result-object'):w.append(reg(op[1],256)<<8|{'return':0x0f,'move-result':0x0a,'move-result-object':0x0c}[n])
            elif n=='const/4':assert -8<=op[2]<8;w.append((op[2]&15)<<12|reg(op[1],16)<<8|0x12)
            elif n=='const/16':assert -32768<=op[2]<32768;w+=[reg(op[1],256)<<8|0x13,op[2]&0xffff]
            elif n=='const':v=op[2]&0xffffffff;w+=[reg(op[1],256)<<8|0x14,v&0xffff,v>>16]
            elif n=='const-string':w+=[reg(op[1],256)<<8|0x1a,si[op[2]]]
            elif n=='new-instance':w+=[reg(op[1],256)<<8|0x22,ti[op[2]]]
            elif n in('iget-object','iput-object'):w+=[reg(op[2],16)<<12|reg(op[1],16)<<8|{'iget-object':0x54,'iput-object':0x5b}[n],fi[op[3].key]]
            elif n in('if-eqz','if-nez'):w+=[reg(op[1],256)<<8|{'if-eqz':0x38,'if-nez':0x39}[n],(at[op[2]]-here)&0xffff]
            elif n=='sget':w+=[reg(op[1],256)<<8|0x60,fi[op[2].key]]
            elif n=='iput':w+=[reg(op[2],16)<<12|reg(op[1],16)<<8|0x59,fi[op[3].key]]
            elif n=='if-lt':w+=[reg(op[2],16)<<12|reg(op[1],16)<<8|0x34,(at[op[3]]-here)&0xffff]
            elif n=='goto':d=at[op[1]]-here;assert -128<=d<128 and d;w.append((d&255)<<8|0x28)
            else:raise ValueError(n)
        assert len(w)==pos
        return struct.pack('<HHHHII',code.regs,code.ins,outs,0,0,len(w))+struct.pack(f'<{len(w)}H',*w)
    H=0x70;off_s=H;off_t=off_s+4*len(strs);off_p=off_t+4*len(types);off_f=off_p+12*len(protos);off_m=off_f+8*len(fields);off_c=off_m+8*len(meths);data=off_c+32*len(classes)
    out=bytearray();maps=[(0,1,0),(1,len(strs),off_s),(2,len(types),off_t),(3,len(protos),off_p)]+([(4,len(fields),off_f)] if fields else [])+[(5,len(meths),off_m),(6,len(classes),off_c)]
    here=lambda:data+len(out)
    def pad():
        while here()%4:out.append(0)
    pad();code_off={};start=here();n=0
    for c in classes:
        for m,_,code in c.direct+c.virtual:pad();code_off[m.key]=here();out.extend(assemble(code));n+=1
    maps.append((0x2001,n,start));pad();lists={};start=here()
    for _,p in protos:
        if p and p not in lists:pad();lists[p]=here();out.extend(struct.pack('<I',len(p))+b''.join(struct.pack('<H',ti[x]) for x in p))
    if lists:maps.append((0x1001,len(lists),start))
    sd=[];start=here()
    for s in strs:sd.append(here());out.extend(uleb(len(s))+s.encode()+b'\0')
    maps.append((0x2002,len(strs),start));cd=[];start=here()
    for c in classes:
        cd.append(here());b=uleb(0)+uleb(len(c.fields))+uleb(len(c.direct))+uleb(len(c.virtual));last=0
        for f,fl in sorted(c.fields,key=lambda x:fi[x[0].key]):b+=uleb(fi[f.key]-last)+uleb(fl);last=fi[f.key]
        for L in(c.direct,c.virtual):
            last=0
            for m,fl,_ in sorted(L,key=lambda x:mi[x[0].key]):assert m.c==c.name;b+=uleb(mi[m.key]-last)+uleb(fl)+uleb(code_off[m.key]);last=mi[m.key]
        out.extend(b)
    maps.append((0x2000,len(classes),start));pad();map_off=here();maps.append((0x1000,1,map_off))
    out.extend(struct.pack('<I',len(maps))+b''.join(struct.pack('<HHII',t,0,k,o) for t,k,o in maps));pad()
    NO=0xffffffff
    ids=b''.join(struct.pack('<I',o) for o in sd)+b''.join(struct.pack('<I',si[t]) for t in types)+b''.join(struct.pack('<III',si[SHORT(r)+''.join(map(SHORT,p))],ti[r],lists.get(p,0)) for r,p in protos)
    ids+=b''.join(struct.pack('<HHI',ti[c],ti[t],si[k]) for c,k,t in fields)+b''.join(struct.pack('<HHI',ti[c],pi[r,p],si[k]) for c,k,r,p in meths)
    ids+=b''.join(struct.pack('<8I',ti[c.name],c.flags,ti[c.sup],0,NO,0,cd[i],0) for i,c in enumerate(classes));assert H+len(ids)==data
    size=data+len(out);rest=struct.pack('<4I',size,H,0x12345678,0)+struct.pack('<2I',0,map_off)+struct.pack('<2I',len(strs),off_s)+struct.pack('<2I',len(types),off_t)+struct.pack('<2I',len(protos),off_p)+struct.pack('<2I',len(fields),off_f if fields else 0)+struct.pack('<2I',len(meths),off_m)+struct.pack('<2I',len(classes),off_c)+struct.pack('<2I',len(out),data)+ids+bytes(out)
    sha=hashlib.sha1(rest).digest();return b'dex\n035\0'+struct.pack('<I',zlib.adler32(sha+rest)&0xffffffff)+sha+rest
