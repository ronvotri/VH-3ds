import unittest
import struct
from copy import deepcopy
from pilot_probe_051 import inspect, sha

class ProbeTest(unittest.TestCase):
    def setUp(self):
        sources = [('abc', 'xyz'), ('short', 'much longer'), ('<X>','<Y>'), ('same','same')]
        pool = b''.join(s.encode()+b'\0' for s,t in sources)
        self.data = b'CFG!' + struct.pack('<II',32,len(pool)+2) + b'R'*20 + pool+b'\xaa\x00'+b'TAIL'
        self.rows = []
        off = 0
        for i,(s,t) in enumerate(sources):
            self.rows.append(dict(id=str(i),pool_offset=off,raw_hex=s.encode().hex(),source=s,vi=t,encoding='utf-8',tags=[],references_known=[{'record_byte_offset':12+i}],file_sha256=sha(self.data)))
            off+=len(s)+1
    def test_success(self):
        candidate, r=inspect(self.data,self.rows)
        self.assertEqual(candidate,self.data[:32]+b'xyz'+self.data[35:])
        self.assertEqual(len(r['changed']),1)
        self.assertEqual(len(r['skipped']),2)
        self.assertEqual(len(r['unchanged']),1)
        self.assertEqual(r['opaque_pool_tail_bytes'],2)
        self.assertTrue(r['pool_only_no_change_byte_identical'])
        self.assertTrue(r['candidate_reversible'])
        self.assertFalse(r['full_cfg_round_trip_verified'])
    def test_hash(self):
        with self.assertRaisesRegex(ValueError,'SHA-256'):
            inspect(self.data+b'!',self.rows)
    def test_offsets(self):
        self.rows[1]['pool_offset']+=1
        with self.assertRaisesRegex(ValueError,'noncontiguous'):
            inspect(self.data,self.rows)
    def test_pool(self):
        self.rows[0]['raw_hex']=b'AAA'.hex()
        with self.assertRaisesRegex(ValueError,'does not match'):
            inspect(self.data,self.rows)
    def test_bounds(self):
        self.rows[0]['references_known'][0]['record_byte_offset']=32
        with self.assertRaisesRegex(ValueError,'reference outside'):
            inspect(self.data,self.rows)
    def test_duplicate(self):
        self.rows[1]['id']=self.rows[0]['id']
        with self.assertRaisesRegex(ValueError,'duplicate ID'):
            inspect(self.data,self.rows)
    def test_noop(self):
        for r in self.rows: r['vi']=r['source']
        candidate, report=inspect(self.data,self.rows)
        self.assertEqual(candidate,self.data)
        self.assertEqual(report['changed'],[])

if __name__=='__main__': unittest.main(verbosity=2)
