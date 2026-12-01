import copy
import struct
import unittest
import zlib
from cfg_import import align,sha,parse,rebuild,import_file

def pad(blob): return blob+b'\xff'*(align(len(blob),16)-len(blob))

def fixture():
    # Two text records, 3/4 params, shared string, null pointer and a sentinel integer.
    keyname=b'TEXT_INFO'; tag=zlib.crc32(keyname)
    raw=[b'Hello',b'World']; pool=b'\0'.join(raw)+b'\0'
    a=struct.pack('<I4sIII',tag,b'\x03\x05\xff\xff',11,0,0)
    b=struct.pack('<I4sIIII',tag,b'\x04\x45\xff\xff',22,1,6,7)
    c=struct.pack('<I4sIII',tag,b'\x03\x05\xff\xff',33,0,0)
    d=struct.pack('<I4sI',tag,b'\x01\x00\xff\xff',0xffffffff)
    entries=pad(a+b+c+d); start=16+len(entries)
    key=struct.pack('<4I',48,1,32,len(keyname)+1)+struct.pack('<2I',tag,0)+b'\xff'*8+pad(keyname+b'\0')
    data=struct.pack('<4I',4,start,len(pool),2)+entries+pad(pool)+key+b'\x01t2b\xfe\x01\x01\0\x01'+b'\0'*7
    def ref(off,typ,label,variant,attr): return dict(record_byte_offset=off,type_hex=typ,label_hash=f'{label:08x}',variant=variant,attribute=attr)
    rows=[]
    for i,(o,s,t,refs) in enumerate([(0,raw[0],'Xin chào',[ref(16,'ffff0503',11,0,None),ref(60,'ffff0503',33,0,None)]),(6,raw[1],'Ồ',[ref(36,'ffff4504',22,1,7)])]):
        rows.append(dict(id=str(i),file_sha256=sha(data),pool_offset=o,raw_hex=s.hex(),source=s.decode(),vi=t,encoding='utf-8',references_known=refs))
    return data,rows

class Tests(unittest.TestCase):
    def setUp(self): self.data,self.rows=fixture()
    def test_actual_ff_footer_padding(self):
        data=self.data[:-6]+b'\xff'*6
        m=parse(data); self.assertEqual(rebuild(data,m,m['raw']),data)
    def test_descriptor_offset_is_not_tag_offset(self):
        self.rows[0]['references_known'][0]['record_byte_offset'] += 4
        with self.assertRaisesRegex(ValueError,'descriptor mismatch'): import_file(self.data,self.rows)
    def test_unapproved_count_discrepancy(self):
        d=bytearray(self.data);struct.pack_into('<I',d,12,3)
        with self.assertRaisesRegex(ValueError,'count mismatch'): parse(d)
    def test_nochange(self):
        m=parse(self.data); self.assertEqual(rebuild(self.data,m,m['raw']),self.data)
    def test_growth_shrink_shared(self):
        candidate,r=import_file(self.data,self.rows); m=parse(candidate)
        self.assertEqual(list(m['raw'].values()),['Xin chào'.encode(),'Ồ'.encode()]); self.assertEqual(list(m['pointers'].values()),[0,len('Xin chào'.encode())+1,0]); self.assertEqual(r['changed'],2)
    def test_hash(self):
        with self.assertRaisesRegex(ValueError,'hash mismatch'): import_file(self.data+b'x',self.rows)
    def test_unknown_ref(self):
        self.rows[0]['references_known'].pop()
        with self.assertRaisesRegex(ValueError,'unaccounted'): import_file(self.data,self.rows)
    def test_wrong_ref(self):
        self.rows[0]['references_known'][0]['label_hash']='deadbeef'
        with self.assertRaisesRegex(ValueError,'label/variant'): import_file(self.data,self.rows)
    def test_missing_row(self):
        with self.assertRaisesRegex(ValueError,'row count'): import_file(self.data,self.rows[:1])
    def test_bad_crc(self):
        m=parse(self.data); d=bytearray(self.data); d[m['key']+32]^=1
        with self.assertRaisesRegex(ValueError,'CRC'): parse(d)
    def test_interior_pointer(self):
        d=bytearray(self.data); struct.pack_into('<I',d,32,1)
        with self.assertRaisesRegex(ValueError,'non-string boundary'): parse(d)
    def test_unknown_type_relocation(self):
        d=bytearray(self.data); d[85]=3; m=parse(d)
        with self.assertRaisesRegex(ValueError,'unknown parameter'): rebuild(d,m,{0:b'longer text',6:b'X'})
    def test_bad_footer(self):
        d=bytearray(self.data); d[-10]=0
        with self.assertRaisesRegex(ValueError,'footer/encoding'): parse(d)
    def test_nul(self):
        self.rows[0]['vi']='x\0y'
        with self.assertRaisesRegex(ValueError,'NUL'): import_file(self.data,self.rows)
    def test_same_length(self):
        self.rows[0]['vi']='HELLO'; self.rows[1]['vi']='WORLD'; c,r=import_file(self.data,self.rows); self.assertEqual(len(c),len(self.data)); self.assertEqual(r['changed'],2)

if __name__=='__main__': unittest.main(verbosity=2)
