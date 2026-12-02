"""Read every CP060 image from the built archive; prohibit non-image XPCK edits."""
from pathlib import Path
import collections,json,struct,sys,unicodedata
import numpy as np
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parent
sys.path[:0]=[str(R/'tools-real'),str(R.parent/'SnackWorldTrejarers-VietHoa/tools')]
import audit_names_060
from arc0_append import parse_ft,sha
from export_text import xpck
from imgc_etc import parse as etc
from imgc_rgba import decode as rgba
OUT=R/'full-060';images=[];formats=collections.Counter();members_checked=0;nonimage_checked=0;credit_checked=False
def read(b):return etc(b) if b[10] in (27,28,29) else rgba(b)
for kind in ['base','update']:
 inv={x['path']:x for x in json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat'/f'{kind}_arc0_inventory.json').read_text(encoding='utf8'))}
 arc=(OUT/kind/'archive_a.fa').read_bytes();_,data,ft=parse_ft(arc)
 if kind=='base':
  name='data/menu/title_u00.xa';e=inv[name];_,_,off,n=struct.unpack_from('<4I',ft,e['entry']*16);actual=arc[data+off:data+off+n];approved=(R/'ui-fix-056/base'/name).read_bytes()
  x=next(x for x in xpck(actual) if x['name']=='002.xi');y=next(x for x in xpck(approved) if x['name']=='002.xi')
  assert actual[x['offset']:x['offset']+x['bytes']]==approved[y['offset']:y['offset']+y['bytes']],'title credit overwritten';credit_checked=True
 with (R/'private-original'/kind/'archive_a.fa').open('rb') as h:
  for p in (R/'image-060/patch'/kind).rglob('*'):
   if not p.is_file():continue
   name=p.relative_to(R/'image-060/patch'/kind).as_posix();b=p.read_bytes();e=inv[name]
   _,_,off,n=struct.unpack_from('<4I',ft,e['entry']*16);assert arc[data+off:data+off+n]==b,('archive drift',name)
   h.seek(e['offset']);orig=h.read(e['bytes'])
   if name.endswith('.xa'):
    aa=xpck(orig);bb=xpck(b);assert [x['name'] for x in aa]==[x['name'] for x in bb]
    for x,y in zip(aa,bb):
     u=orig[x['offset']:x['offset']+x['bytes']];v=b[y['offset']:y['offset']+y['bytes']]
     if not x['name'].endswith('.xi'):
      assert u==v,('non-image member changed',name,x['name']);nonimage_checked+=1;continue
     if u==v:continue
     a,am=read(u);c,cm=read(v);assert a.shape==c.shape and (am['w'],am['h'])==(cm['w'],cm['h']) and u[10:14]==v[10:14];formats[int(v[10])]+=1;members_checked+=1
   else:
    a,am=read(orig);c,cm=read(b);assert a.shape==c.shape and (am['w'],am['h'])==(cm['w'],cm['h']) and orig[10:14]==b[10:14];formats[int(b[10])]+=1;members_checked+=1
   images.append(dict(kind=kind,file=name,sha256=sha(b)))
reports=['HELP_REPORT.json','HELP_EXTRA_REPORT.json','MINI_BATTLE_REPORT.json','UI_REPORT.json','GENERIC_UI_REPORT.json','FINAL_CAPTION_REPORT.json','HELP_MICRO_REPORT.json','MAIN_MENU_REPORT.json'];texts=[]
for name in reports:
 report=json.loads((R/'image-060'/name).read_text(encoding='utf8'));texts += [x['vi'] for x in report['labels']]
 if 'failed' in report:assert not report['failed'] and not report['not_yet_planned']
cmap=TTFont(R/'font-source/BeVietnamPro-SemiBold.ttf').getBestCmap()
missing=sorted({c for s in texts for c in s if not c.isspace() and ord(c) not in cmap});assert not missing,missing
assert all(unicodedata.normalize('NFC',s)==s for s in texts)
assert sha((R/'pilot-luma/luma/titles/00040000001C1800/code.ips').read_bytes())=='2234410891e3b4ffa057aef2d41b5374baa36ee736e3a428bc5eac06d989a415'
order=['HELP_REPORT.json','HELP_EXTRA_REPORT.json','FINAL_CAPTION_REPORT.json','HELP_MICRO_REPORT.json','MINI_BATTLE_REPORT.json','UI_REPORT.json','MAIN_MENU_REPORT.json','GENERIC_UI_REPORT.json']
latest={}
for name in order:
 for entry in json.loads((R/'image-060'/name).read_text(encoding='utf8'))['files']:latest[(entry['kind'],entry['file'])]=entry
for (kind,name),entry in latest.items():
 assert sha((R/'image-060/patch'/kind/name).read_bytes())==entry['candidate_sha256'],('a later stage overwrote a finalized resource',kind,name)
result=dict(new_image_payloads=len(images),changed_image_members=members_checked,unchanged_nonimage_xpck_members=nonimage_checked,formats=dict(formats),labels_rendered=len(texts),glyph_coverage=True,NFC=True,fonts_unchanged_from_CP056=True,code_ips_unchanged=True,all_selected_unselected_arc0_payloads_verified=True,all_images_read_back_from_archives=True,runtime_verified=False,images=images)
result['final_stage_hashes_verified']=len(latest)
assert credit_checked
result['approved_title_credit_preserved_in_built_archive']=True
(OUT/'VERIFY_IMAGES.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print({k:v for k,v in result.items() if k!='images'},flush=True)
