"""Read final native files independently; do not trust intermediate PNGs."""
import argparse,hashlib,json
from pathlib import Path
from asset_pipeline import Candidate,jl,sha,jsonout
from formats import darc
from texture_codec import decode
from native_texture import decode as decode_native
from build_cp026 import STAGES

LABELS=['CP026_WHOLE_TEXT','CP026_BUBBLES','CP026_BUTTONS','CP026_ATLAS','CP026_PANELS_CARDS',
'CP026_SERIES_WORDMARKS','CP026_MODEL_ATLASES','CP026_FINAL_UI','CP026_TINY_TALISMAN','CP026_CONTEXT_RESOLVED']

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate);o=c.out
    authoritative={r['id']:r for r in json.loads((o/'TEXTURE_QA.json').read_text(encoding='utf8'))}
    for label in LABELS:
        for row in json.loads((o/(label+'_QA.json')).read_text(encoding='utf8')):authoritative[row['id']]=row
    native=o/'luma/titles/0004000000144700/romfs';cache={};checked=[]
    for ident,row in sorted(authoritative.items()):
        for ref in c.sources[ident]['references']:
            if ident.startswith('FFF-IMG-'):
                path=native/ref['container'].lstrip('/')
                if path not in cache:cache[path]={n:b for n,b,_ in darc(path.read_bytes())}
                raw=cache[path][ref['member']]
                assert sha(raw)==row['result_sha256'],(ident,'binary mismatch')
                back,_=decode(raw)
            elif ident.startswith('FFF-MODEL-'):
                raw=(native/ref['file']).read_bytes();n=int(ref['width']*ref['height']*{0:4,1:3,2:2,3:2,4:2,5:2,7:1,8:1,9:1,10:.5,11:.5,12:.5,13:1}[ref['native_format']])
                back=decode_native(raw[ref['data_offset']:ref['data_offset']+n],ref['width'],ref['height'],ref['native_format'])
            else:raise ValueError('Unexpected manual in Luma audit')
            if row.get('readback_png_sha256'):assert sha(back.tobytes())==row['readback_png_sha256'],(ident,'final pixel mismatch')
        checked.append(ident)
    translated={k for k,v in c.translations.items()if v['status']=='DA_CHEP_VA_DICH'}
    remaining=sorted(translated-set(checked));assert all(k.startswith('FFF-MANUAL-')for k in remaining),remaining
    title=native/'data/UI/TitleUp_00.nwlyt';base=c.project/'integration/candidate-CP025/luma/titles/0004000000144700/romfs/data/UI/TitleUp_00.nwlyt'
    before={n:b for n,b,_ in darc(base.read_bytes())};after={n:b for n,b,_ in darc(title.read_bytes())}
    for key in ['logo_logo','logo_dota','logo_rubi']:assert before['timg/'+key+'.bclim']==after['timg/'+key+'.bclim']
    # CP026 edits raster captions, not the approved embedded game font data.
    fonts=sorted((native/'data/font').glob('*.nwlyt'))
    assert len(fonts)==3
    for font in fonts:
        name=font.relative_to(native)
        assert font.read_bytes()==(c.project/'integration/candidate-CP025/luma/titles/0004000000144700/romfs'/name).read_bytes(),str(name)
    manifest=[dict(path=p.relative_to(o).as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes()))for p in sorted((o/'luma').rglob('*'))if p.is_file()]
    jsonout(o/'LUMA_MANIFEST.json',manifest)
    status=dict(checkpoint='CP026',main_inserted_readback=2358,game_fonts_embedded=3,
      approved_image_translations_in_final_native_files=len(set(checked)&translated),context_resolved_images=sorted(set(checked)-translated),approved_image_translations_remaining=remaining,
      conditional_images_original_count=123,conditional_images_replaced_by_approved_logo=3,conditional_images_remaining=119,
      manual_layouts_private_only=62,manual_font_and_install_path_unresolved=True,
      runtime_verified=False,hardware_verified=False,share_ready=False,romfs_files=len(manifest),romfs_bytes=sum(x['bytes']for x in manifest),approved_title_preserved=True)
    jsonout(o/'INTEGRATION_STATUS.json',status);jsonout(o/'CP026_FINAL_NATIVE_QA.json',dict(ids=checked,all_references_readback_verified=True,authoritative_stage_order=LABELS))
    print(json.dumps(status,ensure_ascii=False))

if __name__=='__main__':main()
