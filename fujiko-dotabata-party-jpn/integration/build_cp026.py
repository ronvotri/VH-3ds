"""Sequential, reproducible CP026 art candidate. No runtime claims."""
import argparse,subprocess,sys
from pathlib import Path

STAGES=['localize_text_assets.py','localize_manga_bubbles.py','localize_buttons.py',
'localize_atlas_strips.py','localize_panels_cards.py','localize_series_wordmarks.py',
'localize_model_atlases.py','localize_final_ui.py','localize_tiny_talisman.py','localize_context_resolved.py']

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();here=Path(__file__).resolve().parent
    subprocess.run([sys.executable,str(here/'build_all.py'),'--project',a.project,'--out',a.out],check=True)
    for stage in STAGES:
        subprocess.run([sys.executable,str(here/stage),'--project',a.project,'--candidate',a.out],check=True)
    subprocess.run([sys.executable,str(here/'audit_cp026.py'),'--project',a.project,'--candidate',a.out],check=True)

if __name__=='__main__':main()
