import struct
import unittest
from xf_audit import audit, decompress, maps, required_vietnamese, read_container


def raw(b): return struct.pack('<I',len(b)<<3)+b


def font(v=1, extra=(), bad_index=False):
    # Test both FNT variants; all data is synthetic, not a game font.
    metric=struct.pack('<bbBB',0,-1,8,12) if v else struct.pack('<IbbBB',8,0,-1,8,12)
    codes=[65,0x0111,*extra]
    def cmap(codes):
        return b''.join(struct.pack('<HHI',c,(8<<10)|(1 if bad_index else 0),0) if v else struct.pack('<HH',c,1 if bad_index else 0) for c in codes)
    tables=[metric,cmap(codes),cmap(codes)] if v else [metric,cmap([65]),cmap([65]),cmap(codes),cmap(codes)]
    table_start=28 if v else 32
    header=bytearray(table_start+4*len(tables));header[:6]=b'FNTC01' if v else b'FNTC00'
    data=bytearray(header)
    for i,t in enumerate(tables):
        data.extend(b'\0'*((-len(data))%4)); off=len(data)//4
        width= (4 if i==0 else 8) if v else (8 if i==0 else 4)
        struct.pack_into('<HH',data,table_start+4*i,off,len(t)//width)
        data.extend(raw(t))
    return bytes(data)


def archive(magic=b'XPCK'):
    f=font(); width=12 if magic==b'XPCK' else 10
    fis=((width+3)//4)*4; start=20+fis; ds=(len(f)+3)//4*4
    header=magic+struct.pack('<6HI',1,5,start//4,start//4,fis//4,0,ds//4)
    entry=b'\0'*(width-8)+struct.pack('<HHHBB',0,0,len(f),0,0)
    return header+entry+b'\0'*(fis-width)+f+b'\0'*(ds-len(f))


class Tests(unittest.TestCase):
    def test_vietnamese(self):
        r=required_vietnamese(); self.assertEqual(len(r),196); self.assertTrue(set(map(ord,'ẮẵặỄệỒỡựỵĐđ'))<=r)
    def test_raw(self): self.assertEqual(decompress(raw(b'abc'),3),(b'abc',0))
    def test_lz(self): self.assertEqual(decompress(struct.pack('<I',6*8+1)+b'\x10ABC\x00\x02',6)[0],b'ABCABC')
    def test_rle(self): self.assertEqual(decompress(struct.pack('<I',6*8+4)+b'\x02ABC\x80Z',6)[0],b'ABCZZZ')
    def test_huffman8(self): self.assertEqual(decompress(struct.pack('<I',4*8+3)+b'\x01\xc0AB'+struct.pack('<I',0x50000000),4)[0],b'ABAB')
    def test_huffman4(self): self.assertEqual(decompress(struct.pack('<I',2*8+2)+b'\x01\xc0\x01\x02'+struct.pack('<I',0x50000000),2)[0],b'\x21\x21')
    def test_bad_lz(self):
        with self.assertRaisesRegex(ValueError,'backreference'): decompress(struct.pack('<I',3*8+1)+b'\x80\0\0',3)
    def test_bad_size(self):
        with self.assertRaisesRegex(ValueError,'size'): decompress(raw(b'ab'),3)
    def test_xpck(self): self.assertEqual(maps(archive())['archive'],'XPCK')
    def test_xfsp(self): self.assertEqual(maps(archive(b'XFSP'))['archive'],'XFSP')
    def test_fnt00(self): self.assertIn(0x111,maps(font(0))['maps']['small_unicode_raw'])
    def test_fnt01(self): self.assertIn(0x111,maps(font())['maps']['large_unicode'])
    def test_missing(self): self.assertEqual(audit(font())['tables']['large_unicode']['covered_required'],2)
    def test_compare(self):
        r=audit(font(extra=(0x1eaf,)),before=font())['tables']['large_unicode']; self.assertEqual(r['added_codes'],[0x1eaf]); self.assertEqual(r['removed_codes'],[])
    def test_metric_bounds(self):
        with self.assertRaisesRegex(ValueError,'metric index'): maps(font(bad_index=True))
    def test_truncated(self):
        with self.assertRaises(ValueError): maps(archive()[:-8])
    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError,'duplicate glyph'): maps(font(extra=(65,)))

if __name__=='__main__': unittest.main(verbosity=2)
