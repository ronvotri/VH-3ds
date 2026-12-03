"""Fresh CP027 build; no game state or source dump mutations."""
import argparse,subprocess,sys
from pathlib import Path

STAGES=['localize_effect_groups.py','localize_context_comic_models.py','localize_shop_signs.py',
'localize_instruction_shots.py','localize_final_illustrations.py','localize_manual_approved.py','localize_manual_context.py','localize_compact_buttons.py','repack_manual_private.py']

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();here=Path(__file__).resolve().parent
    subprocess.run([sys.executable,str(here/'build_cp026.py'),'--project',a.project,'--out',a.out],check=True)
    for script in STAGES:subprocess.run([sys.executable,str(here/script),'--project',a.project,'--candidate',a.out],check=True)
    subprocess.run([sys.executable,str(here/'audit_cp027.py'),'--project',a.project,'--candidate',a.out],check=True)

if __name__=='__main__':main()
