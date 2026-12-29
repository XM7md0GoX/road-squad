# Android's binary XML and resource table, following ResourceTypes.h
import struct
def pool(strs): # string pool, UTF-16
    data=b'';off=[]
    for s in strs:e=s.encode('utf-16-le');assert len(e)//2<0x8000;off.append(len(data));data+=struct.pack('<H',len(e)//2)+e+b'\0\0'
    data+=b'\0'*(-len(data)%4);start=28+4*len(strs);return struct.pack('<HHIIIIII',1,28,start+len(data),len(strs),0,0,start,0)+struct.pack(f'<{len(off)}I',*off)+data
ANDROID='http://schemas.android.com/apk/res/android'
ATTR=dict(theme=0x01010000,label=0x01010001,icon=0x01010002,name=0x01010003,exported=0x01010010,launchMode=0x0101001d,screenOrientation=0x0101001e,configChanges=0x0101001f,drawable=0x01010199,minSdkVersion=0x0101020c,versionCode=0x0101021b,versionName=0x0101021c,targetSdkVersion=0x01010270,allowBackup=0x01010280,glEsVersion=0x01010281,required=0x0101028e,hardwareAccelerated=0x010102d3)
REF,TEXT,DEC,HEX,BOOL=1,3,0x10,0x11,0x12
def axml(root):
    # root: (tag, {attribute: (type, value)}, [children]); a name with a leading ':' belongs to no namespace
    used=set();plain=[]
    def add(s):
        if s not in plain:plain.append(s)
    def walk(n):
        add(n[0])
        for k,(t,v) in n[1].items():
            if k[0]==':':add(k[1:])
            else:used.add(k)
            if t==TEXT:add(v)
        for c in n[2]:walk(c)
    add('android');add(ANDROID);walk(root);ids=sorted(used,key=ATTR.get);strs=ids+[s for s in plain if s not in ids or True];ix={s:i for i,s in reversed(list(enumerate(strs[len(ids):],len(ids))))};at={s:i for i,s in enumerate(ids)};NO=0xffffffff
    body=pool(strs)+struct.pack('<HHI',0x180,8,8+4*len(ids))+b''.join(struct.pack('<I',ATTR[s]) for s in ids);line=[1]
    def node(t,ext):line[0]+=1;return struct.pack('<HHIII',t,16,16+len(ext),line[0],NO)+ext
    def emit(n):
        A=[]
        for k,(t,v) in sorted(n[1].items(),key=lambda x:ATTR.get(x[0],1<<32)):
            own=k[0]==':';ni=ix[k[1:]] if own else at[k];raw=ix[v] if t==TEXT else NO;val=raw if t==TEXT else (NO if v else 0) if t==BOOL else v
            A.append(struct.pack('<IIIHBBI',NO if own else ix[ANDROID],ni,raw,8,0,t,val&NO))
        r=node(0x102,struct.pack('<IIHHHHHH',NO,ix[n[0]],20,20,len(A),0,0,0)+b''.join(A))
        for c in n[2]:r+=emit(c)
        return r+node(0x103,struct.pack('<II',NO,ix[n[0]]))
    ns=struct.pack('<II',ix['android'],ix[ANDROID]);body+=node(0x100,ns)+emit(root)+node(0x101,ns)
    return struct.pack('<HHI',3,8,8+len(body))+body
def config(density=0,sdk=0):
    c=bytearray(64);struct.pack_into('<I',c,0,64);struct.pack_into('<H',c,14,density);struct.pack_into('<H',c,24,sdk);return bytes(c)
def table(package,kind,entries,sets):
    # entries: names; sets: list of (config, {name: file path})
    files=[];[files.append(p) for _,m in sets for p in m.values() if p not in files]
    types,keys=pool([kind]),pool(entries);spec=struct.pack('<HHIBBHI',0x202,16,16+4*len(entries),1,0,0,len(entries))
    for e in entries:spec+=struct.pack('<I',(0x100 if any(c[14:16]!=b'\0\0' and e in m for c,m in sets) else 0)|(0x400 if any(c[24:26]!=b'\0\0' and e in m for c,m in sets) else 0))
    body=spec
    for c,m in sets:
        off=[];ent=b''
        for i,e in enumerate(entries):
            if e in m:off.append(len(ent));ent+=struct.pack('<HHI',8,0,i)+struct.pack('<HBBI',8,0,TEXT,files.index(m[e]))
            else:off.append(0xffffffff)
        head=20+len(c);start=head+4*len(entries);body+=struct.pack('<HHIBBHII',0x201,head,start+len(ent),1,0,0,len(entries),start)+c+struct.pack(f'<{len(off)}I',*off)+ent
    name=package.encode('utf-16-le').ljust(256,b'\0');assert len(name)==256
    pkg=struct.pack('<I',0x7f)+name+struct.pack('<IIIII',288,1,288+len(types),len(entries),0)+types+keys+body
    pkg=struct.pack('<HHI',0x200,288,8+len(pkg))+pkg;g=pool(files);return struct.pack('<HHII',2,12,12+len(g)+len(pkg),1)+g+pkg
