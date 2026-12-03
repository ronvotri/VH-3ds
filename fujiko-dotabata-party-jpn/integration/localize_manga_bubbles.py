"""Reflow approved translations inside reviewed white speech-bubble interiors.

Flood-fill recovers the white bubble behind source lettering. Illustration,
transparent pixels, the black border and tails outside the interior stay exact.
Native dimensions/UV are retained; unfit text is deferred, never clipped.
"""
import argparse
import collections
import json

import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from asset_pipeline import Candidate,jsonout

BUBBLES={72,83,101,127,141,142,192,193,194,228,229,246,285,
    359,375,389,390,399,420,421,432,433,450,464,471,475,476,477,
    502,509,510,521,543,544,559,581,592,593,594,627,640,641,653,654,
    1087,1088}


def components(mask):
    remaining=set(zip(*np.where(mask)));out=[]
    while remaining:
        seed=remaining.pop();q=collections.deque([seed]);pts=[seed]
        while q:
            y,x=q.popleft()
            for v in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
                if v in remaining:remaining.remove(v);q.append(v);pts.append(v)
        if len(pts)>70:
            component=np.zeros_like(mask)
            for y,x in pts:component[y,x]=True
            out.append(component)
    return out


def interior(image):
    rgba=np.asarray(image)
    white=(rgba[:,:,:3].min(axis=2)>235)&(rgba[:,:,3]>235)
    result=[]
    # Label before filling: otherwise an interior divider between adjacent
    # balloons can be mistaken for lettering and merge their white regions.
    for component in components(white):
        padded=Image.new('L',(image.width+2,image.height+2))
        padded.paste(Image.fromarray(component.astype('uint8')*255),(1,1))
        ImageDraw.floodfill(padded,(0,0),128)
        result.append(np.asarray(padded)[1:-1,1:-1]!=128)
    return result


def run_interval(row):
    best=None;start=None
    for i,v in enumerate(list(row)+[False]):
        if v and start is None:start=i
        if not v and start is not None:
            if best is None or i-start>best[1]-best[0]:best=(start,i)
            start=None
    return best


def fit_polygon(text,mask,fontpath,minimum=8,padding=2):
    # Padding is inside the bubble, so accents can never hit the border.
    safe=(np.asarray(Image.fromarray(mask.astype('uint8')*255).filter(ImageFilter.MinFilter(padding*2+1)))>0)if padding else mask.copy()
    yy,xx=np.where(safe)
    if len(yy)==0:raise ValueError('No bubble interior')
    y0,y1=int(yy.min()),int(yy.max())+1
    middle=float(yy.mean());words=text.replace('\n',' ').split()
    for px in range(min(24,y1-y0),minimum-1,-1):
        font=ImageFont.truetype(str(fontpath),px)
        bounds=font.getbbox(' '.join(words),anchor='ls')
        ascent=-bounds[1];step=bounds[3]-bounds[1]+1
        best=None
        for start in range(y0,max(y0+1,y1-step+1),2):
            wi=0;lines=[];y=start
            while y+step<=y1 and wi<len(words):
                interval=run_interval(safe[y:y+step].all(axis=0))
                if interval is None:break
                left,right=interval
                line=''
                while wi<len(words):
                    test=(line+' '+words[wi]).strip()
                    if font.getlength(test)>right-left:break
                    line=test;wi+=1
                if not line:break
                lines.append((line,left,right,y));y+=step
            if wi!=len(words):continue
            ink=Image.new('L',(mask.shape[1],mask.shape[0]));draw=ImageDraw.Draw(ink)
            for line,left,right,y in lines:
                x=(left+right-font.getlength(line))/2
                draw.text((x,y+ascent),line,font=font,anchor='ls',fill=255)
            pixels=np.asarray(ink)>0
            if np.any(pixels&~safe):continue
            score=abs((start+y)/2-middle)
            if best is None or score<best[0]:best=(score,ink,lines)
        if best:
            return best[1],dict(font_pixels=px,lines=[l[0]for l in best[2]])
    raise ValueError(f'Full translation cannot fit bubble at minimum {minimum}px')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate);pending=[]
    for number in sorted(BUBBLES):
        ident=f'FFF-IMG-{number:04d}';row=c.translations[ident];old,_=c.source(ident)
        parts=row['vi'].split('／');masks=interior(old)
        if len(parts)!=len(masks):
            if len(masks)==1 and number in {544,559}:parts=['\n'.join(parts)]
            else:
                pending.append(dict(id=ident,reason='Bubble/segment count needs explicit regions',bubbles=len(masks),segments=len(parts)));continue
        # Source dialogue entries are ordered Japanese right-to-left; apply
        # each translated segment to its own original bubble, not globally.
        masks.sort(key=lambda m:float(np.where(m)[1].mean()),reverse=True)
        new=old.copy();all_masks=np.zeros((old.height,old.width),bool);details=[]
        try:
            for part,mask in zip(parts,masks):
                try:ink,detail=fit_polygon(part,mask,c.font)
                except ValueError:
                    try:
                        ink,detail=fit_polygon(part,mask,c.font.parent/'NotoSansCondensed-SemiBold.ttf')
                        detail['font_face']='Noto Sans Condensed SemiBold (75% width)'
                    except ValueError:
                        ink,detail=fit_polygon(part,mask,c.font.parent/'NotoSansExtraCondensed-SemiBold.ttf',minimum=7 if number==593 else 8,padding=1 if number==593 else 2)
                        detail['font_face']='Noto Sans ExtraCondensed SemiBold (62.5% width)'
                new.paste((255,255,255,255),(0,0,old.width,old.height),Image.fromarray(mask.astype('uint8')*255))
                new.paste((0,0,0,255),(0,0,old.width,old.height),ink)
                all_masks|=mask;details.append(detail)
        except ValueError as error:
            pending.append(dict(id=ident,reason=str(error)));continue
        before=np.asarray(old);after=np.asarray(new)
        assert np.array_equal(before[~all_masks],after[~all_masks])
        c.put(ident,new,'speech-bubble-reflow',dict(bubbles=details,illustration_border_and_exterior_pixels_exact=True))
    print(json.dumps(c.flush('CP026_BUBBLES'),ensure_ascii=False))
    jsonout(c.out/'CP026_BUBBLES_DEFERRED.json',pending)
    print(json.dumps(dict(deferred=pending),ensure_ascii=False))


if __name__=='__main__':main()
