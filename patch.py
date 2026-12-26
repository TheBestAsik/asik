import zipfile,struct,re,sys
cnt=0
def fix(s):
    return re.sub(r'(?<![\w./])essentials\.(?=[a-z*<\x01{]|$)','asik.',s).replace('/essentials ','/asik ')
def patch(b):
    global cnt
    n=struct.unpack('>H',b[8:10])[0];o=10;i=1;u={};S=[]
    while i<n:
        t=b[o];o+=1
        if t==1:
            l=struct.unpack('>H',b[o:o+2])[0];u[i]=b[o+2:o+2+l];o+=2+l
        elif t in(3,4,9,10,11,12,17,18):o+=4
        elif t in(5,6):o+=8;i+=1
        elif t==15:o+=3
        else:
            if t==8:S.append(o)
            o+=2
        i+=1
    out=bytearray(b);add=b'';c=n
    for p in S:
        raw=u[struct.unpack('>H',b[p:p+2])[0]]
        try:s=raw.decode('utf-8')
        except: continue
        v=fix(s)
        if v!=s:
            v=v.encode();add+=b'\x01'+struct.pack('>H',len(v))+v
            out[p:p+2]=struct.pack('>H',c);c+=1;cnt+=1
    if c==n:return b
    out[o:o]=add;out[8:10]=struct.pack('>H',c);return bytes(out)

def plugin(t):
    t=t.replace('name: Essentials\n','name: Asik\nprovides: [Essentials]\n',1).replace('authors: [','authors: [TheBestAsik, ',1)
    out=[];cmd=None;incmd=False
    for line in t.split('\n'):
        if re.match(r'^\S',line): incmd=line.startswith('commands:')
        m=re.match(r'^  (\S+):\s*$',line)
        if m and incmd: cmd=m[1]
        m=re.match(r'^(\s+aliases: )\[(.*)\]\s*$',line)
        if m and incmd:
            a=[x.strip() for x in m[2].split(',') if x.strip()]
            names=set(a)|{cmd}
            b=['a'+x[1:] if x.startswith('e') and x[1:] in names else x for x in a]
            if cmd=='essentials': b+=['asik','aasik']
            line=m[1]+'['+', '.join(b)+']'
        out.append(line)
    return fix('\n'.join(out))

src=zipfile.ZipFile(sys.argv[1])
dst=zipfile.ZipFile(sys.argv[2],'w',zipfile.ZIP_DEFLATED)
for i in src.infolist():
    d=src.read(i);f=i.filename
    if f.endswith('.class') and f.startswith(('com/earth2me','net/essentialsx')): d=patch(d)
    elif f=='plugin.yml': d=plugin(d.decode()).encode()
    elif f in('config.yml','kits.yml','worth.yml'): d=fix(d.decode()).encode()
    elif f.startswith('messages') and f.endswith('.properties'):
        lines=[]
        for l in d.decode('utf-8').split('\n'):
            k,sep,v=l.partition('=')
            if sep and not l.startswith('#'): v=re.sub(r'\bEssentialsX?\b(?![/.])','Asik',fix(v))
            lines.append(k+sep+v)
        d='\n'.join(lines).encode()
    dst.writestr(i,d)
dst.close();print('patched',cnt)
