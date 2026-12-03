"""Final native readback and owner-requested menu/style regression audit."""
import argparse,json,collections
from pathlib import Path
import numpy as np
from PIL import Image
from asset_pipeline import Candidate,sha,jsonout,jl
from formats import darc,btxt
from texture_codec import decode
from native_texture import decode as decode_native
from native_repack import restore_controls
from layout_uv import windows
from audit_cp026 import LABELS as BASE_LABELS

LABELS=['CP027_EFFECT_GROUPS','CP027_COMIC_MODEL','CP027_SHOP_SIGNS','CP027_INSTRUCTION_SHOTS','CP027_FINAL_ILLUSTRATIONS','CP027_MANUAL_APPROVED','CP027_MANUAL_CONTEXT','CP027_COMPACT_BUTTONS']

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate);o=c.out;native=o/'luma/titles/0004000000144700/romfs'
    records={x['id']:x for x in json.loads((o/'TEXTURE_QA.json').read_text(encoding='utf8'))}
    for stage in BASE_LABELS+LABELS:
        for row in json.loads((o/(stage+'_QA.json')).read_text(encoding='utf8')):records[row['id']]=row
    cache={};models=collections.defaultdict(list);game=[];manual=[];partial=[]
    for ident,row in sorted(records.items()):
        for ref in c.sources[ident]['references']:
            if ident.startswith('FFF-IMG-'):
                path=native/ref['container'].lstrip('/')
                if path not in cache:cache[path]={n:b for n,b,_ in darc(path.read_bytes())}
                raw=cache[path][ref['member']];assert sha(raw)==row['result_sha256'],(ident,'binary mismatch');back,_=decode(raw)
            elif ident.startswith('FFF-MANUAL-'):
                raw=(o/'private-manual-textures'/ref['file']).read_bytes();assert sha(raw)==row['result_sha256'];back,_=decode(raw)
            else:
                raw=(native/ref['file']).read_bytes();bpp={0:4,1:3,2:2,3:2,4:2,5:2,7:1,8:1,9:1,10:.5,11:.5,12:.5,13:1}[ref['native_format']]
                n=int(ref['width']*ref['height']*bpp);off=ref['data_offset']
                back=decode_native(raw[off:off+n],ref['width'],ref['height'],ref['native_format']);models[ref['file']].append((off,off+ref['bytes']))
            if row.get('readback_png_sha256'):assert sha(back.tobytes())==row['readback_png_sha256'],(ident,'pixel mismatch')
        (manual if ident.startswith('FFF-MANUAL-')else game).append(ident)
        if row.get('partial_translation'):partial.append(ident)
    # All game layout/animation bytes remain source-exact, including selection
    # panes and UV indices. Only image and font members are localized.
    layout_count=animation_count=0
    for path in sorted(native.rglob('*.nwlyt')):
        rel=path.relative_to(native);source={n:b for n,b,_ in darc((c.project/'local-original/romfs'/rel).read_bytes())}
        current={n:b for n,b,_ in darc(path.read_bytes())};assert source.keys()==current.keys()
        for name,b in source.items():
            if name.endswith(('.bclyt','.bclan')):
                assert b==current[name],str(rel)+':'+name
                layout_count+=name.endswith('.bclyt');animation_count+=name.endswith('.bclan')
    for filename,ranges in models.items():
        old=(c.project/'local-original/romfs'/filename).read_bytes();new=(native/filename).read_bytes();assert len(old)==len(new)
        ranges=sorted(set(ranges));end=0
        for start,stop in ranges:
            if start>end:assert old[end:start]==new[end:start],filename
            end=max(end,stop)
        assert old[end:]==new[end:],filename
    # Recheck all BTXT indices, original labels/variants/descriptors and exact
    # control restoration against the canonical CP024 mapping.
    srcrows={x['id']:x for x in jl(c.project/'ban_giao/Fujiko-DotabataParty-JPN-BoTaiLieu-VietHoa-20261130/KY_THUAT/BTXT_SOURCE.jsonl')}
    target={x['id']:x['vi']for x in jl(c.project/'integration/handoff-CP024/KET_QUA_MAIN/CONSOLIDATED_MAIN.jsonl')}
    translated=checked=0
    for sourcefile in (c.project/'local-original/romfs').rglob('*.btxt'):
        rel=sourcefile.relative_to(c.project/'local-original/romfs');out=native/rel
        before=btxt(sourcefile.read_bytes());after=btxt(out.read_bytes()if out.exists()else sourcefile.read_bytes())
        assert len(before)==len(after)
        for x,y in zip(before,after):
            for key in ['index','label','variant','descriptor_hex','pool_base']:assert x[key]==y[key],(str(rel),key)
            ident='FFF-JPN::/'+rel.as_posix()+'#'+str(x['index']).zfill(5)
            expected=restore_controls(target[ident],srcrows[ident])if ident in target else x['source_raw']
            assert y['source_raw']==expected,ident;translated+=ident in target;checked+=1
    assert translated==2358 and checked==2504
    # Approved title and embedded game fonts are immutable across CP027.
    title='data/UI/TitleUp_00.nwlyt';base=c.project/'integration/candidate-CP025/luma/titles/0004000000144700/romfs'
    before={n:b for n,b,_ in darc((base/title).read_bytes())};after={n:b for n,b,_ in darc((native/title).read_bytes())}
    for name in ['logo_logo','logo_dota','logo_rubi']:assert before['timg/'+name+'.bclim']==after['timg/'+name+'.bclim']
    for font in (native/'data/font').glob('*.nwlyt'):assert font.read_bytes()==(base/font.relative_to(native)).read_bytes()
    expected=['Thông tin đồng đội','Hướng dẫn','Lưu và tạm dừng'];ref=c.sources['FFF-IMG-0804']['references'][0]
    original=(c.project/'local-original/romfs'/ref['container'].lstrip('/')).read_bytes()
    menu_image,_=c.source('FFF-IMG-0804');mapping=windows(original,ref['member'],menu_image.width,menu_image.height)
    assert c.translations['FFF-IMG-0804']['vi'].split('／')==expected
    assert [(x['pane'],x['rectangle'])for x in mapping]==[('title_00',[0,0,128,32]),('title_01',[0,32,128,64]),('title_02',[0,64,128,96])]
    iconboxes={
     'FFF-MANUAL-IMG-001':[(88,22,98,31),(91,34,101,42),(89,46,101,54)],
     'FFF-MANUAL-IMG-007':[(104,26,115,37),(107,40,118,49),(105,54,118,63)],
     'FFF-IMG-0712':[(98,24,107,33),(98,37,108,46),(98,50,109,59)]}
    menus=[]
    for ident,boxes in iconboxes.items():
        row=records[ident];labels=[x['text']for x in row['caption_fields']if x['text']in expected];assert labels==expected
        old,_=c.source(ident);back=Image.open(o/'art-CP026'/row['method']/(ident+'-readback.png')).convert('RGBA')
        for box in boxes:assert old.crop(box).tobytes()==back.crop(box).tobytes(),(ident,'input icon changed',box)
        menus.append(dict(id=ident,ordered_labels=labels,original_icons_pixel_exact=True))
    styles=[]
    def visit(value,ident):
        if isinstance(value,dict):
            if value.get('style')=='white_black_outline':
                assert value.get('fill')=='#ffffff'and value.get('outline')=='#000000';styles.append(ident)
            for x in value.values():visit(x,ident)
        elif isinstance(value,list):
            for x in value:visit(x,ident)
    for row in records.values():visit(row,row['id'])
    keeps=[]
    for name in ['CP027_NO_CHANGE_REVIEW.json','CP027_ART_KEEP_REVIEW.json']:keeps+=json.loads((o/name).read_text(encoding='utf8'))
    conditional={k for k,v in c.translations.items()if v['status']=='CAN_KIEM_NGU_CANH'}
    covered=set(records)|{x['id']for x in keeps}|{'FFF-IMG-2584','FFF-IMG-2585','FFF-IMG-2586'}
    unresolved=sorted((conditional-covered)|set(partial))
    manifest=[dict(path=p.relative_to(o).as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes()))for p in sorted((o/'luma').rglob('*'))if p.is_file()]
    jsonout(o/'LUMA_MANIFEST.json',manifest)
    report=dict(game_images_native_readback=len(game),manual_images_private_readback=len(manual),partial_manual_images=partial,
     unchanged_game_layout_members=layout_count,unchanged_game_animation_members=animation_count,model_files_checked=len(models),
     main_text_records=translated,all_btxt_strings_checked=checked,menu_bindings=mapping,menu_screenshot_checks=menus,
     white_black_outline_fields=len(styles),approved_title_and_three_fonts_unchanged=True,context_unresolved=unresolved,
     explicitly_preserved_art_or_guides=len(keeps),runtime_verified=False,hardware_verified=False)
    jsonout(o/'CP027_FINAL_NATIVE_QA.json',report)
    jsonout(o/'INTEGRATION_STATUS.json',dict(checkpoint='CP027',**report,romfs_files=len(manifest),romfs_bytes=sum(x['bytes']for x in manifest),manual_not_in_luma=True,manual_font_and_install_path_unverified=True,share_ready=False))
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':main()
