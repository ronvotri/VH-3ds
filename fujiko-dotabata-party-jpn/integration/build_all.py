"""Reproducible CP025 technical candidate; not a runtime-tested release."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--project',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args();here=Path(__file__).resolve().parent
    shared=['--project',str(a.project.resolve())]
    handoff=here.parent/'CP024'
    font=here/'assets/font/NotoSans-SemiBold.ttf'
    def run(script,args):
        subprocess.run([sys.executable,str(here/script),*shared,*map(str,args)],check=True)
    run('build_candidate.py',['--handoff',handoff,'--out',a.out])
    run('embedded_font.py',['--candidate',a.out,'--ttf',font,'--license',font.parent/'OFL-NotoSans.txt'])
    run('texture_labels.py',['--candidate',a.out,'--handoff',handoff,'--ttf',font])
    run('title_redraw.py',['--candidate',a.out,'--logo',here/'assets/TinhHoaHoiTu-title-v1.png'])
    files=[]
    for p in sorted((a.out/'luma').rglob('*')):
        if p.is_file():
            files.append({'path':p.relative_to(a.out).as_posix(),'bytes':p.stat().st_size,
                          'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    (a.out/'LUMA_MANIFEST.json').write_text(json.dumps(files,indent=2)+'\n',encoding='utf8')
    status={'checkpoint':'CP025','main_inserted_readback':2358,
        'game_fonts_embedded':3,'image_translations_integrated_unverified':78,
        'image_translations_not_integrated':539,
        'conditional_images_original_count':123,
        'conditional_images_replaced_by_user_title_design':3,
        'conditional_images_remaining':120,
        'manual_layouts_private_only':62,'runtime_verified':False,
        'hardware_verified':False,'share_ready':False,
        'romfs_files':len(files),'romfs_bytes':sum(f['bytes']for f in files)}
    (a.out/'INTEGRATION_STATUS.json').write_text(json.dumps(status,indent=2)+'\n',encoding='utf8')
    print('CP025 candidate:',len(files),'RomFS files;',sum(f['bytes']for f in files),'bytes')


if __name__=='__main__':main()
