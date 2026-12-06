"""Tách số liệu dân số từ PDF Cục Thống kê (đã chuyển bằng pdftotext -layout).
Cách dùng: python3 tools_demog_parse.py <thư mục chứa dsgk1.txt, ng.txt> <ra raw.json>
  dsgk1.txt: Điều tra Dân số giữa kỳ 2024 – Kết quả chủ yếu (Biểu 1, Biểu 5)
  ng.txt:    Niên giám Thống kê 2025 (biểu 17, 19, 20, 30, 37, 39, 46, 53, 58, 61)
Số dòng của từng biểu là của bản PDF đã tải; bản khác cần dò lại."""
import re,json,sys,unicodedata
W=sys.argv[1]
def key(s):
    s=unicodedata.normalize('NFD',s.lower()); s=''.join(c for c in s if unicodedata.category(c)!='Mn').replace('đ','d')
    s=s.replace('thanh pho ','').replace('tp. ','').replace('tp.','').replace('tp ','').replace('–','-')
    s=re.sub(r'[^a-z]','',s)
    return {'hochiminh':'hcm','thuathienhue':'hue','bariavungtau':'brvt'}.get(s,s)
f=lambda x: float(x.replace('.','').replace(',','.')) if x not in('-','..') else None
# --- DSGK Bieu 5
D=open(W+'/dsgk1.txt').read().split('\n')
b5={}
for l in D[4568:4700]:
    m=re.match(r'^\s+([^\d]+?)\s{2,}([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s*$',l)
    if m:
        k=key(m.group(1)); v=[f(x) for x in m.groups()[1:]]
        if k not in b5: b5[k]=dict(sr=v[0],sr_u=v[1],sr_r=v[2],dep=v[3],a014=v[4],a1564=v[5],a65=v[6],aging=v[7])
# --- Bieu 1 pop 2024
b1={}
for l in D[4080:4300]:
    m=re.match(r'^\s+([A-ZĐÂ][^\d]+?)\s{2,}(\d[\d\s]+)$',l)
    if m:
        k=key(m.group(1)); n=m.group(2).split()
        if k not in b1 and len(n)>=3: b1[k]=[int(x) for x in n]
# --- Nien giam
L=open(W+'/ng.txt').read().split('\n')
def grab(a,b):
    out={}; pend=None
    for l in L[a:b]:
        m=re.match(r'^\s*([^\d\(\)]+?)\s{2,}([\d\-][\d\s,\.\-]*)$',l)
        if m and m.group(1).strip():
            k=key(m.group(1).split(' - ')[0]); k='brvt' if k=='baria' else k
            if k not in out: out[k]=m.group(2).split()
            pend=None; continue
        m2=re.match(r'^\s*([A-ZĐ][^\d]+?)\s*$',l)
        if m2 and 4<=len(m2.group(1).strip())<30: pend=key(m2.group(1).split(' - ')[0]); continue
        m3=re.match(r'^\s*(-?\d[\d\s,\-]+)$',l)
        if m3 and pend:
            if pend not in out: out[pend]=m3.group(1).split()
            pend=None
    return out
T={'pop':(5910,6060),'fem':(6212,6361),'urb':(6361,6511),'tfr':(7508,7657),'nmig':(8482,8632),'le':(8697,8850),'lf':(9408,9560),'emp':(10139,10290),'inf':(10542,10692),'trn':(10841,10994)}
NG={k:grab(a,b) for k,(a,b) in T.items()}
json.dump(dict(b5=b5,b1=b1,ng=NG),open(sys.argv[2],'w'),ensure_ascii=False)
print(len(b5),len(b1),{k:len(v) for k,v in NG.items()})
print(list(b5)[:12]); print(list(b1)[:12]); print(list(NG['tfr'])[:12])
