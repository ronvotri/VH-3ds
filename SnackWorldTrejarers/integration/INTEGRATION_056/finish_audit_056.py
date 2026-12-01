from pathlib import Path
import json,re,collections,unicodedata as ud
R=Path(__file__).resolve().parent;OUT=R/'full-056';A=R/'image-audit-056'
def norm(s):
 return re.sub(r'[^a-z0-9]','', ''.join(c for c in ud.normalize('NFD',s.lower().replace('đ','d')) if not ud.combining(c)))
catalog=json.loads((A/'CATALOG.json').read_text(encoding='utf8'))['entries'];original=json.loads((A/'OCR.json').read_text(encoding='utf8'));patched=json.loads((A/'PATCHED_OCR.json').read_text(encoding='utf8'));lookup={(x['source_kind'],x['file'],x['member']):x for x in patched}
upfiles={x['path'] for x in json.loads((R.parent/'SnackWorldTrejarers-VietHoa/khao_sat/update_arc0_inventory.json').read_text(encoding='utf8'))}
effective=[x for x in catalog if x['source_kind']=='update' or x['file'] not in upfiles]
manual=json.loads((R/'ui-fix-056/REPORT.json').read_text(encoding='utf8'));extra=json.loads((R/'ui-extra-056/REPORT.json').read_text(encoding='utf8'))['archives'];vi=[]
for record in manual:
 for change in record['changes']:vi+=change['labels']
for record in extra:vi += [x['vi'] for x in record['changes']]
allowed={norm(x) for x in vi}|{norm(x) for x in ['Snack','Snacks','Jara','Buster','SnaTunes','SnaPedia','SnaPort','Fairy Pon','StreetPass','HP','JP','ATK','DEF','EXP','Lv','RPG','DLC','START','SELECT','Nintendo','LEVEL-5','NO BRAND']}
rows=[json.loads(x) for x in (R/'sw050_export/QA049_POLISH033.jsonl').read_text(encoding='utf8').splitlines()]
for x in rows:
 if x['source']==x['vi'] and any(s in x['file'] for s in ['/item/','/chara/','/skill/','hackslash_technic','music_app_menu','movie_app_menu']):allowed.add(norm(re.sub('<[^>]*>','',x['vi'])))
remaining=[];no_ocr=[];seen=set();counts=collections.Counter()
for ref in effective:
 key=ref['source_kind'],ref['file'],ref['member'];actual=lookup.get(key);value=actual or original.get(ref['sha256']);h=actual['sha256'] if actual else ref['sha256']
 if h in seen:continue
 seen.add(h)
 if value is None:
  no_ocr.append(dict(ref,reason='32px effect/mask inspected separately; normal decoder unsupported'));continue
 candidates=[]
 for s in value['strings']:
  text=s['text'];conf=s['confidence']
  if re.search('[ぁ-ヿ一-龯]',text) and conf>=.65:candidates.append(dict(s,reason='Japanese_or_CJK_OCR_candidate'))
  elif re.search('[A-Za-z]{2,}',text) and conf>=(.9 if len(norm(text))<3 else .85) and norm(text) not in allowed:candidates.append(dict(s,reason='unclassified_Latin_OCR_candidate'))
 if candidates:
  remaining.append(dict(ref,actual_sha256=h,patched=actual is not None,candidates=candidates,manual_review_required=True))
  counts['nested_menu_atlas' if ref['member'] else ref['file'].rsplit('/',2)[-2]]+=1
(OUT/'IMAGES_REQUIRING_REVIEW.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in remaining),encoding='utf8')
summary=dict(all_source_image_references=len(catalog),all_unique_source_images=len({x['sha256'] for x in catalog}),original_unique_images_OCR_scanned=len(original),effective_v32_image_references=len(effective),effective_unique_after_patch=len(seen),patched_UI_image_references=len(patched),images_with_possible_remaining_text=len(remaining),remaining_groups=dict(counts),tiny_effect_masks_not_OCR_scanned=no_ocr,OCR_is_not_translation_or_visual_completion_proof=True,manual_image_archives=len(manual),extra_image_archives=len(extra),extra_labels=sum(len(x['changes']) for x in extra))
(OUT/'IMAGE_AUDIT_SUMMARY.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
report=json.loads((OUT/'REPORT.json').read_text(encoding='utf8'));blocked=[x for x in report['details'] if x['status']=='blocked'];(OUT/'BLOCKED_FILES.json').write_text(json.dumps(blocked,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in summary.items() if k!='tiny_effect_masks_not_OCR_scanned'}))
