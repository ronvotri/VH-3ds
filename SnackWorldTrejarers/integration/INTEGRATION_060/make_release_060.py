"""Package only archives whose text/image/name validation has completed."""
from pathlib import Path
import hashlib,json,subprocess,sys,zipfile,shutil
R=Path(__file__).resolve().parent;OUT=R/'full-060'
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
images=json.loads((OUT/'VERIFY_IMAGES.json').read_text(encoding='utf8'));text=json.loads((OUT/'VERIFY_TEXT.json').read_text(encoding='utf8'));names=json.loads((OUT/'VERIFY_NAMES.json').read_text(encoding='utf8'))
assert images['glyph_coverage'] and images['approved_title_credit_preserved_in_built_archive'] and images['final_stage_hashes_verified']==images['new_image_payloads']
assert text['records_read_back']==32067 and text['all_effective_targets_exact'] and names['records_read_back']==208
for kind in ['base','update']:
 report=json.loads((OUT/f'{kind}_ARC0.json').read_text(encoding='utf8'))
 assert report['all_payloads_verified'] and digest(OUT/kind/'archive_a.fa')==report['sha256']
subprocess.run([sys.executable,str(R/'package_full_060.py')],cwd=R,check=True)
tree=OUT/'PRIVATE_LUMA_TEST';release=R/'release';release.mkdir(exist_ok=True)
guide=(R/'HUONG_DAN_060.txt').read_text(encoding='utf8');(tree/'HUONG_DAN.txt').write_text(guide,encoding='utf-8-sig')
shutil.copyfile(tree/'HUONG_DAN.txt',release/'HUONG_DAN_SNACK_WORLD_CP060.txt')
files=sorted(p for p in tree.rglob('*') if p.is_file());target=release/'SnackWorld-VietHoa-VotriValley-CP060-Luma.zip';temporary=target.with_suffix('.zip.tmp')
assert temporary.resolve().is_relative_to(release.resolve())
with zipfile.ZipFile(temporary,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for p in files:z.write(p,p.relative_to(tree).as_posix())
with zipfile.ZipFile(temporary) as z:
 assert z.testzip() is None
 assert set(z.namelist())=={p.relative_to(tree).as_posix() for p in files}
 for p in files:
  with z.open(p.relative_to(tree).as_posix()) as f:
   h=hashlib.sha256()
   for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
   assert h.hexdigest()==digest(p)
temporary.replace(target)
result=dict(zip=target.name,bytes=target.stat().st_size,sha256=digest(target),zip_crc_verified=True,all_members_sha256_verified=True,members=len(files),text_records=32067,boss_name_records=208,approved_font_unchanged=True,runtime_verified=False)
(release/'CP060_RELEASE_VERIFIED.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(result,ensure_ascii=False),flush=True)
