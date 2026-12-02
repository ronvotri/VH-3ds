"""Guarded readers for this dump. Unknown metadata stays opaque."""
import struct, re

def u16(b,p): return struct.unpack_from('<H',b,p)[0]
def u32(b,p): return struct.unpack_from('<I',b,p)[0]

def darc(b):
    assert b[:4] == b'darc' and b[4:6] == b'\xff\xfe'
    table, size, data = struct.unpack_from('<III',b,16)
    count = u32(b,table+8)
    assert 0 < count < 100000 and table+12*count <= len(b)
    names = table+12*count
    stack = []
    for i in range(count):
        flag,off,length = struct.unpack_from('<III',b,table+12*i)
        pos = names+(flag&0xffffff); end=pos
        while b[end:end+2] != b'\0\0':
            end += 2
            assert end+2 <= len(b)
        name = b[pos:end].decode('utf-16le')
        while stack and i >= stack[-1][1]: stack.pop()
        if flag>>24:
            if i: stack.append((name,length))
        else:
            assert data <= off <= off+length <= len(b)
            path='/'.join([x[0] for x in stack]+[name])
            assert '..' not in path.split('/') and not path.startswith('/')
            yield path,b[off:off+length],off

def btxt(b):
    assert b[:8] == bytes.fromhex('00000000241012ff')
    labels,texts = struct.unpack_from('<HH',b,8)
    assert 0 < labels <= texts < 100000
    pos=12; groups=[]; variants=0
    for i in range(labels):
        n, attrs = struct.unpack_from('<HH',b,pos)
        assert 0 < n < 256 and attrs < 256
        end=pos+4+4*n+4*attrs
        assert end <= len(b)
        groups.append(dict(label_index=i,variants=n,descriptor_offset=pos,
                           descriptor_hex=b[pos:end].hex(),first_text=variants))
        variants += n; pos=end
    assert variants == texts
    pointers = struct.unpack_from('<'+'I'*(labels+texts),b,pos)
    base=pos+4*(labels+texts)
    assert pointers[0] == 0 and all(base+x < len(b) for x in pointers)
    names=[]
    for p in pointers[:labels]:
        end=b.index(0,base+p)
        names.append(b[base+p:end].decode('ascii'))
    result=[]
    for g,label in zip(groups,names):
        for variant in range(g['variants']):
            i=g['first_text']+variant; start=base+pointers[labels+i]; end=start
            assert start%2 == 0
            while b[end:end+2] != b'\0\0':
                end += 2
                assert end+2 <= len(b)
            text=b[start:end].decode('utf-16le')
            result.append(dict(index=i,label=label,variant=variant,string_offset=start,
                               string_end=end,pointer_offset=pos+4*(labels+i),pool_base=base,
                               raw_hex=b[start:end+2].hex(),source_raw=text,**g))
    return result

# Ruby markers are UTF-16 codepoints 0x1700/0x1800/0x1900, not printable Lao.
RUBY = re.compile('([\u1700\u1701])([^\u1700\u1701\u1800\u1900]*)\u1800([^\u1700\u1701\u1800\u1900]*)\u1900')
def text_for_translation(s):
    ruby=[]
    def repl(m):
        ruby.append(dict(base=m[2],reading=m[3],start_codepoint=ord(m[1]))); return m[2]
    visible=RUBY.sub(repl,s)
    controls=[]
    out=[]
    for ch in visible:
        cp=ord(ch)
        if (cp<32 and ch not in '\n\t') or 0xE000<=cp<=0xF8FF or 0x1000<=cp<0x2000:
            token='{C'+str(len(controls))+'}'
            controls.append(dict(token=token,codepoint=cp,utf16_hex=ch.encode('utf-16le').hex()))
            out.append(token)
        else: out.append(ch)
    return ''.join(out),ruby,controls

def sections(b,magic):
    assert b[:4] == magic and b[4:6] == b'\xff\xfe'
    pos=u16(b,6)
    assert u32(b,12)==len(b)
    while pos+8<=len(b):
        tag=b[pos:pos+4].decode('ascii'); n=u32(b,pos+4)
        assert n>=8 and pos+n<=len(b)
        yield tag,pos,b[pos:pos+n]
        pos += n
    assert pos == len(b)
