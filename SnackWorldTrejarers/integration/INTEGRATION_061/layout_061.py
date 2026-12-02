"""Native-metric Vietnamese wrapping. Tags are opaque and retain their order."""
import re,functools,math
TAG=re.compile(r'<[^<>]*>')
MARK=re.compile('\ue000'+r'(\d+)'+'\ue001')
FUNCTION_WORDS=set('và hoặc của là để với thì mà nhưng vì bởi từ tại đến trong vào như cho một những các được bị sẽ đã đang cũng'.split())
NO_BREAK_PAIRS={tuple(s.split()) for s in ['thảm họa','huyền thoại','người hùng','nhân vật','thế giới','chăm sóc','giới hạn','can đảm','thực sự','hiền lành','công chúa','nhà vua','bệ hạ','phiêu lưu','nhiệm vụ','cảm ơn','lải nhải','mạnh mẽ','nghiêm trọng','tiện lợi','thời gian','chúng tôi','chúng ta','bọn mình','bọn tớ','bọn tôi','đồng đội','trang bị','vũ khí','kỹ năng','sức mạnh','bí mật','cơ hội','hiện tại','bất tận']}

def policy(row):
    path=row['file'];source=row['source'];vi=row['vi']
    if '/movie/' in path:return ('intro',276,4 if row['index']==0 else 2,'ft_sml')
    if '/phs/' in path:
        clean=TAG.sub('',source).replace('\\n',' ')
        notice=('trợ giúp' in vi.lower() or '<CG>' in vi or 'đã nhận được' in vi.lower() or 'ban danh hiệu' in vi.lower() or 'limit break' in vi.lower() or len(clean)>60 or source.count('\\n')>=3)
        return ('phase_notice',252,6,'ft_sml') if notice else ('choice',108,3,'ft_sml')
    if '/ev/' in path or ('/map/' in path and '_npc' in path):return ('dialogue',228,3,'ft_nrm')
    # Fixed item/help/menu grids have separate row geometry. Do not merge their
    # headings or bullet lists while repairing speech bubbles and subtitles.
    return None

def tag_width(tag):
    if tag=='<NBSP>':return 3
    if tag in {'<PNAME>','<PNAME-CAP>','<PLAYER_NAME>','<NAME>','<NEW_NAME>','<HOST_NAME>','<FRIEND>','<GUEST_NAME>','<USER_NAME>','<NAME1>','<NAME2>'}:return 64
    if any(k in tag for k in ['ITEM_NAME','CHARA_NAME','SKILL_NAME','QUEST_NAME','SELECT_NAME','TRADE_NAME','TECHNIC_NAME','CATEGORY','LICENSE_TEXT','NICK_NAME','TITLE','HONOR_NAME']):return 108
    if tag.startswith('<MK_') or tag=='<GZ>':return 16
    if any(k in tag for k in ['NUM','PRICE','HOUR','MINUTE','YEAR','MONTH','DAY','MONEY','RATE','<LV>','<VAL>']):return 30
    return 0

def text_width(text,glyphs):
    width=0;last=0
    for m in TAG.finditer(text):
        width+=sum(glyphs.get(ord(c),(12,))[0] for c in text[last:m.start()]);width+=tag_width(m[0]);last=m.end()
    return width+sum(glyphs.get(ord(c),(12,))[0] for c in text[last:])

def wrap_segment(text,limit,glyphs,preserve_pairs=True):
    tags=[]
    def hide(m):tags.append(m[0]);return '\ue000'+str(len(tags)-1)+'\ue001'
    hidden=TAG.sub(hide,text)
    def restore(s):return MARK.sub(lambda m:tags[int(m[1])],s).replace('\ue002 ','').replace('\ue002','')
    words=[]
    for word in hidden.replace('\\n',' ').split():
        if text_width(restore(word),glyphs)>limit and '-' in word:words.extend(word.replace('-','-\ue002 ').split())
        else:words.append(word)
    if not words:return [restore(''.join(words))]
    units=[];pending=''
    for w in words:
        real=restore(w)
        if not TAG.sub('',real) and text_width(real,glyphs)==0:pending+=w
        else:units.append(pending+w);pending=''
    if pending:
        if units:units[-1]+=pending
        else:return [restore(pending)]
    widths=[text_width(restore(w),glyphs) for w in units]
    if any(w>limit for w in widths):raise ValueError('single atom exceeds width: '+repr(restore(units[widths.index(max(widths))])))
    gap=glyphs[32][0];n=len(units)
    # Find the smallest line count, then balance only among equally short layouts.
    best=[None]*(n+1);best[n]=(0,0.0,[])
    for a in range(n-1,-1,-1):
        linew=0;candidate=None
        for b in range(a,n):
            linew+=widths[b]+(gap if b>a else 0)
            if linew>limit:break
            ending_word=TAG.sub('',restore(units[b])).strip('.,!?…:;“”\"').lower()
            next_word=TAG.sub('',restore(units[b+1])).strip('.,!?…:;“”\"').lower() if b+1<n else ''
            if preserve_pairs and (ending_word,next_word) in NO_BREAK_PAIRS:continue
            if best[b+1] is None:continue
            count,cost,tail=best[b+1]
            ending=TAG.sub('',restore(units[b])).strip('.,!?…:;“”\"').lower()
            penalty=((limit-linew)/limit)**2*8
            if b<n-1 and ending in FUNCTION_WORDS:penalty+=12
            if b==n-1 and b==a and a>0:penalty+=10
            option=(count+1,cost+penalty,[' '.join(units[a:b+1])]+tail)
            if candidate is None or option[:2]<candidate[:2]:candidate=option
        assert candidate is not None;best[a]=candidate
    return [restore(line) for line in best[0][2]]

def content(s):return re.sub(r'\s+','',s.replace('\\n','').replace('<PG>',''))

def reflow(text,row,glyphs):
    pol=policy(dict(row,vi=text))
    if pol is None:return text,None
    category,limit,rows,face=pol
    if any(t in text for t in ['<IF_HERO>','<ELSE_HEROINE>','<ENDIF_HERO>']):return text,dict(category=category,held='conditional branch layout')
    # Two known malformed tags were inherited from the English source itself.
    normalized=text.replace('<\\nPG>','<PG>').replace('<\\nCG>','<CG>')
    oldtags=TAG.findall(normalized)
    chunks=normalized.split('<PG>');new=[];extra_pages=0
    for chunk in chunks:
        if category=='phase_notice' or (category=='intro' and row['index']==0):
            lines=[line for original_line in chunk.split('\\n') for line in wrap_segment(original_line,limit,glyphs)]
        else:lines=wrap_segment(chunk,limit,glyphs)
        if category=='intro' and len(lines)>rows:raise ValueError('intro exceeds native rows')
        if category=='choice' and len(lines)>rows:
            lines=wrap_segment(chunk,124,glyphs);limit=124
            if len(lines)>rows:lines=wrap_segment(chunk,124,glyphs,preserve_pairs=False)
            if len(lines)>rows:raise ValueError('choice needs concise wording')
        if category=='dialogue':
            # Balance four lines as 2+2 rather than leaving a one-line last page.
            count=math.ceil(len(lines)/rows);base,extra=divmod(len(lines),count);at=0;pages=[]
            for page in range(count):
                length=base+(page<extra);pages.append('\\n'.join(lines[at:at+length]));at+=length
            # The name tab sits on the bubble's first native text row. Reserve
            # that row rather than shifting glyph metrics outside their cell.
            pages=[re.sub(r'^((?:<[^<>]*>)*)',lambda m:m[0]+'\\n',p,count=1) for p in pages]
            extra_pages+=max(0,len(pages)-1);new.append('<PG>'.join(pages))
        else:new.append('\\n'.join(lines))
    result='<PG>'.join(new)
    assert [x for x in TAG.findall(result) if x!='<PG>']==[x for x in oldtags if x!='<PG>']
    assert TAG.findall(result).count('<PG>')==oldtags.count('<PG>')+extra_pages
    assert content(result)==content(normalized)
    widths=[text_width(line,glyphs) for p in result.split('<PG>') for line in p.split('\\n')]
    assert max(widths,default=0)<=limit
    return result,dict(category=category,limit=limit,lines=[len(p.split('\\n')) for p in result.split('<PG>')],max_width=max(widths,default=0),extra_native_pages=extra_pages,face=face,speaker_padding_rows=1 if category=='dialogue' else 0,source_tag_repair=normalized!=text)
