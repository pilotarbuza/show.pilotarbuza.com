# Из каких сцен собирается каждый ролик игры. Внутри группы звук и картинка идут без шва
import json, os
D=os.path.dirname(os.path.abspath(__file__)); S3=D+'/../show3d'
G=dict(open=['in1','in2','in3','in4','in5','in6','in7'],cannon=['cannon'],guil=['guil1','guil2'],cof=['cof1','cof2','cof3'],toa=['toa1','toa2'],fin=['fin1','fin2','fin3','bis'],idc=['idc'],idd=['idd'],idh=['idh'],w1=['w1'],w2=['w2'],w3=['w3'],l1=['l1'],l2=['l2'],l3=['l3'])
ORDER='pro in1 in2 in3 in4 in5 in6 in7 cannon guil1 guil2 cof1 cof2 cof3 toa1 toa2 fin1 fin2 fin3 bis idc idd idh w1 w2 w3 l1 l2 l3'.split(); NUM={k:f'{i:02d}' for i,k in enumerate(ORDER,1)}
C=json.load(open(S3+'/cues.json')); LOOP=('idc','idd','idh')
SHOW=ORDER[:20]   # весь показ одним файлом: пролог … поклон
def film(f,t):   # время сцены -> время ролика: повторы и перемотки сдвигают всё, что после них
    c=0
    for a,b,d,k in f['segs']:
        if not k and a-1e-6<=t<=b+1e-6: return c+t-a
        c+=d
    return c
