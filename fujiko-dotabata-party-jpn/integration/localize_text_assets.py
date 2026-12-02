"""CP026: reviewed whole-label and standalone effect textures, not screenshot art.

Atlas strips, buttons, decorated logos, character cards and manga are handled
separately. Explicit ID lists are review decisions, not language heuristics.
"""
import argparse
import json
import re

import numpy as np
from PIL import Image
from asset_pipeline import Candidate,text_image,jsonout

PURE = set(range(909,1008,2)) | set(range(1209,1226)) | {
    162,163,164,176,320,321,398,415,416,445,454,558,620,
    725,804,812,1063,1064,1065,1074,1127,1138,1149,1150,1156,
    1196,1197,1198,1199,1258,
    1323,1328,1332,1336,1342,1346,1350,1354,1358,1362,1366,1370,
    1376,1380,1384,1389,1395,1402,1409,
    1436,1437,1438,1439,1440,1441,1442,1443,1469,1470,1471,1472,
    1478,1504,1505,1506,1518,1519,1520,1521,1522,
    1542,1543,1544,1545,1546,1547,1548,1559,
    1582,1583,1584,1585,1586,1587,1598,1602,
    1611,1612,1613,1614,1615,1616,1622,1624,1664,1669,1670,1671,
    1703,1725,1727,1761,1766,1769,1782,
    1803,1804,1805,1806,1807,1808,1809,1810,1811,1814,1820,
    1827,1828,1829,1844,1845,1846,1847,1868,
    1937,1938,1939,1940,1941,1942,1943,1944,1945,1946,
    2184,2185,2186,2187,2188,2189,2191,2208,2210,2230,2237,2247,
    2250,2251,2252,2265,2266,2267,2268,2269,2275,2276,2278,2279,
    2280,2283,2284,2287,2289,
    2312,2313,2314,2315,2316,2317,2322,2328,2338,2339,2340,2341,
    2342,2343,2345,2396,2397,2398,2399,2402,2403,2404,2405,2406,
    2411,2412,2431,2434,2437,2438,2441,2442,2445,2448,2473,2475,
    2483,2486,2493,2515,2516,2517,2518,2520,2521,2522,2523,
    2547,2548,2549,2550,2551,2570,2572,2587,2590,2594}
# These are text-only 3D effects. Atlas panels and objects/sign artwork stay out.
MODEL_EXCLUDE={49,52,65,66,67,68,87,90,117,289,348,571,617,655}


def colors(old,row):
    if 'sub' in row['references'][0].get('container','') and row['references'][0]['member'].endswith('Name_00.bclim'):
        return '#ffffff','#052a78'
    a=np.asarray(old);solid=a[a[:,:,3]>200]
    if len(solid)==0:return '#ffffff','#162642'
    rgb=solid[:,:3].astype('int16');sat=rgb.max(axis=1)-rgb.min(axis=1)
    colorful=rgb[sat>75]
    if len(colorful)>10:
        # Use actual source palette; retain its bright hue rather than choosing
        # a new arbitrary category color. Outline is selected for contrast.
        rounded=(colorful//17*17).astype('uint8')
        unique,counts=np.unique(rounded,axis=0,return_counts=True)
        fill=tuple(map(int,unique[counts.argmax()]))
        dark=(rgb.max(axis=1)<60).sum();light=(rgb.min(axis=1)>220).sum()
        return fill,('#ffffff'if light>dark else '#10131d')
    bright=(rgb.min(axis=1)>190).sum();dark=(rgb.max(axis=1)<80).sum()
    return ('#ffffff','#192338')if bright>=dark else ('#111111','#ffffff')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',required=True);ap.add_argument('--candidate',required=True)
    a=ap.parse_args();c=Candidate(a.project,a.candidate)
    done={r['id']for r in json.loads((c.project/'integration/candidate-CP025/TEXTURE_QA.json').read_text(encoding='utf8'))}
    pending=[]
    for ident,tr in c.translations.items():
        if ident in done or tr['status']!='DA_CHEP_VA_DICH':continue
        number=int(ident.split('-')[-1]);is_model=ident.startswith('FFF-MODEL-')
        if is_model:
            if number in MODEL_EXCLUDE or '／'in tr['vi']:continue
        elif not ident.startswith('FFF-IMG-') or number not in PURE:continue
        old,_=c.source(ident);row=c.sources[ident]
        # 0804 contains three separate menu labels at fixed vertical slots.
        if number==804 and not is_model:
            try:
                rendered=Image.new('RGBA',old.size)
                for text,box in zip(tr['vi'].split('／'),[(0,0,128,35),(0,38,128,75),(0,78,128,128)]):
                    im,detail=text_image(text,(box[2]-box[0],box[3]-box[1]),c.font,'#80b4ea','white',maxlines=2)
                    rendered.alpha_composite(im,(box[0],box[1]))
                details={'fixed_slots':3,'parts':tr['vi'].split('／')}
            except ValueError as error:
                pending.append({'id':ident,'reason':str(error)});continue
        else:
            fill,stroke=colors(old,row)
            maxlines=2 if number in {1518,1519,1520,1521,1868}and not is_model else None
            try:rendered,details=text_image(tr['vi'],old.size,c.font,fill,stroke,maxlines=maxlines)
            except ValueError as error:
                pending.append({'id':ident,'reason':str(error)});continue
        # Opaque-only texture formats must retain the original background.
        if old.getchannel('A').getextrema()==(255,255):
            bg=Image.new('RGBA',old.size,old.getpixel((0,0)))
            bg.alpha_composite(rendered);rendered=bg
        c.put(ident,rendered,'reviewed-whole-text',details)
    result=c.flush('CP026_WHOLE_TEXT')
    jsonout(c.out/'CP026_WHOLE_TEXT_DEFERRED.json',pending)
    print(json.dumps(dict(result,deferred=pending),ensure_ascii=False))


if __name__=='__main__':main()
