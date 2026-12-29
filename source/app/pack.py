# zip with aligned files, then the v2 signature: source.android.com/docs/security/apksigning/v2
import struct,zlib,hashlib
def zipped(files): # (name, bytes, compress?)
    out=bytearray();cd=b'';T,D=(12<<11),((2026-1980)<<9|12<<5|29)
    for name,data,comp in files:
        n=name.encode();crc=zlib.crc32(data)&0xffffffff;m=0;body=data
        if comp:
            z=zlib.compressobj(9,zlib.DEFLATED,-15);b=z.compress(data)+z.flush()
            if len(b)<len(data):body,m=b,8
        off=len(out);extra=b''
        if m==0:
            gap=-(off+30+len(n))%4
            if gap:gap+=8;extra=struct.pack('<HHH',0xd935,gap-4,4)+b'\0'*(gap-6) # the alignment field that Android's own tools use
        out+=struct.pack('<IHHHHHIIIHH',0x04034b50,20,0,m,T,D,crc,len(body),len(data),len(n),len(extra))+n+extra
        if m==0:assert len(out)%4==0,name
        out+=body;cd+=struct.pack('<IHHHHHHIIIHHHHHII',0x02014b50,20,20,0,m,T,D,crc,len(body),len(data),len(n),0,0,0,0,0,off)+n
    return bytes(out),cd,len(files)
end=lambda n,size,off:struct.pack('<IHHHHIIH',0x06054b50,0,0,n,n,size,off,0)
L=lambda b:struct.pack('<I',len(b))+b
def signed(files,key,cert):
    from cryptography.hazmat.primitives import hashes,serialization as se;from cryptography.hazmat.primitives.asymmetric import padding
    body,cd,n=zipped(files);chunks=[];sha=lambda b:hashlib.sha256(b).digest();MB=1<<20
    for part in(body,cd,end(n,len(cd),len(body))): # while hashing, the end record points at the signing block, which starts where the files end
        for i in range(0,len(part),MB):c=part[i:i+MB];chunks.append(sha(b'\xa5'+struct.pack('<I',len(c))+c))
    top=sha(b'\x5a'+struct.pack('<I',len(chunks))+b''.join(chunks));ALG=0x0103;der=cert.public_bytes(se.Encoding.DER);pub=key.public_key().public_bytes(se.Encoding.DER,se.PublicFormat.SubjectPublicKeyInfo)
    data=L(L(struct.pack('<I',ALG)+L(top)))+L(L(der))+L(b'');sig=key.sign(data,padding.PKCS1v15(),hashes.SHA256())
    signer=L(data)+L(L(struct.pack('<I',ALG)+L(sig)))+L(pub);value=L(L(signer));pair=struct.pack('<QI',4+len(value),0x7109871a)+value
    size=len(pair)+24;block=struct.pack('<Q',size)+pair+struct.pack('<Q',size)+b'APK Sig Block 42';return body+block+cd+end(n,len(cd),len(body)+len(block))
