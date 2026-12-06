"""Dựng demog.json (lớp Dân số của lens.js) cho 34 tỉnh mới từ 63 tỉnh cũ.
Cách dùng: python3 tools_demog.py provinces.json demog.json raw.json lfs.json
  raw.json: ra từ tools_demog_parse.py; lfs.json: Table 5, Table 10 (theo vùng) của Báo cáo Điều tra Lao động việc làm 2024.
Gộp tỉnh: số tuyệt đối cộng dồn, tỷ lệ bình quân gia quyền (xem NOTE)."""
import json,sys,re,unicodedata
R=json.load(open(sys.argv[3])); LF=json.load(open(sys.argv[4]))
P=json.load(open(sys.argv[1]))
def key(s):
    s=unicodedata.normalize('NFD',s.lower()); s=''.join(c for c in s if unicodedata.category(c)!='Mn').replace('đ','d')
    s=s.replace('thanh pho ','').replace('tp. ','').replace('tp.','').replace('tp ','').replace('–','-')
    s=re.sub(r'[^a-z]','',s)
    return {'hochiminh':'hcm','thuathienhue':'hue','bariavungtau':'brvt'}.get(s,s)
f=lambda x: float(x.replace(',','.'))
REG={'R1':'hagiang caobang backan tuyenquang laocai dienbien laichau sonla yenbai hoabinh thainguyen langson bacgiang phutho',
 'R2':'hanoi vinhphuc bacninh quangninh haiduong haiphong hungyen thaibinh hanam namdinh ninhbinh',
 'R3':'thanhhoa nghean hatinh quangbinh quangtri hue danang quangnam quangngai binhdinh phuyen khanhhoa ninhthuan binhthuan',
 'R4':'kontum gialai daklak daknong lamdong','R5':'binhphuoc tayninh binhduong dongnai brvt hcm',
 'R6':'longan tiengiang bentre travinh vinhlong dongthap angiang kiengiang cantho haugiang soctrang baclieu camau'}
RG={k:r for r,v in REG.items() for k in v.split()}
assert len(RG)==63
# sector employment structure by region (LFS 2024 text, Table 2.5 commentary), industry = 100-agri-serv
SEC={'ENTIRE COUNTRY':(26.4,33.5,40.2),'R1':(42.8,28.9,28.3),'R2':(11.5,43.3,45.1),'R3':(28.3,31.6,40.1),'R4':(67.4,9.5,23.1),'R5':(8.4,42.9,48.7),'R6':(35.7,25.7,38.6)}
OCC={'1':'Lãnh đạo, quản lý','2':'Chuyên môn bậc cao','3':'Chuyên môn bậc trung','4':'Nhân viên văn phòng','5':'Dịch vụ, bán hàng','6':'Lao động có kỹ năng nông lâm thủy sản','7':'Thợ thủ công và liên quan','8':'Thợ vận hành máy, lái xe, lắp ráp','9':'Lao động giản đơn','10':'Khác'}
for r,v in LF['t10'].items(): v['1']=round(100-sum(v.values()),1)
def ag5(t):  # LF age groups -> 6 buckets
    g=lambda *k: round(sum(t[x] for x in k),1)
    return {'15-24':g('15-19','20-24'),'25-34':g('25-29','30-34'),'35-44':g('35-39','40-44'),'45-54':g('45-49','50-54'),'55-64':g('55-59','60-64'),'65+':g('65+')}
out={}
for p in P:
    parts=[key(m) for m in p['merged']]
    W=[]; miss=[]
    for k in parts:
        b1=R['b1'].get(k); b5=R['b5'].get(k)
        if not b1 or not b5: miss.append(k); continue
        W.append((k,b1,b5))
    tot=sum(b[0] for _,b,_ in W); male=sum(b[1] for _,b,_ in W); fem=sum(b[2] for _,b,_ in W)
    urb24=sum(b[3] for _,b,_ in W)
    w=lambda fld: sum(b[0]*s[fld] for _,b,s in W)/tot
    a014=w('a014'); a1564=w('a1564'); a65=w('a65')
    den=sum(b[0]*s['a014'] for _,b,s in W)
    aging=sum(b[0]*s['a014']*s['aging'] for _,b,s in W)/den
    # yearbook 2025 prel (last col)
    ng=R['ng']; Y=lambda t,k: f(ng[t][k][-1])
    pop25=sum(Y('pop',k) for k in parts); lf25=sum(Y('lf',k) for k in parts); emp25=sum(Y('emp',k) for k in parts)
    fem25=sum(Y('fem',k) for k in parts); urb25=sum(Y('urb',k) for k in parts)
    pw=lambda t: sum(Y(t,k)*Y('pop',k) for k in parts)/pop25
    lw=lambda t: sum(Y(t,k)*Y('lf',k) for k in parts)/lf25
    ew=lambda t: sum(Y(t,k)*Y('emp',k) for k in parts)/emp25
    regs={}
    for k in parts: regs[RG[k]]=regs.get(RG[k],0)+Y('lf',k)
    rw=lambda tab: {g: round(sum(LF[tab][r][g]*v for r,v in regs.items())/lf25,1) for g in LF[tab]['R1']}
    lfage=ag5(rw('t5')); occ=rw('t10'); occ={OCC[k]:v for k,v in sorted(occ.items(),key=lambda x:-x[1])}
    sec=[round(sum(SEC[r][i]*v for r,v in regs.items())/lf25,1) for i in range(3)]
    out[p['name']]=dict(
      parts=p['merged'], pop24=tot, male_pct=round(male*100/tot,1), female_pct=round(fem*100/tot,1), sex_ratio=round(male*100/fem,1),
      urban24_pct=round(urb24*100/tot,1),
      a014=round(a014,1), a1564=round(a1564,1), a65=round(a65,1), aging=round(aging,1),
      dep=round((a014+a65)*100/a1564,1), dep_young=round(a014*100/a1564,1), dep_old=round(a65*100/a1564,1),
      pop25=round(pop25,1), female25_pct=round(fem25*100/pop25,1), urban25_pct=round(urb25*100/pop25,1),
      tfr=round(pw('tfr'),2), life=round(pw('le'),1), netmig=round(pw('nmig'),1),
      lf25=round(lf25,1), lfpr=round(lf25*100/pop25,1), emp25=round(emp25,1), informal=round(ew('inf'),1), trained=round(lw('trn'),1),
      lf_age=lfage, sector=dict(nong_lam_thuy_san=sec[0],cong_nghiep_xay_dung=sec[1],dich_vu=sec[2]), occ=occ,
      regions={r:round(v*100/lf25) for r,v in regs.items()}, est=len(parts)>1, miss=miss)
NAT=dict(
  dsgk=dict(sex_ratio=99.2,a014=23.3,a1564=67.4,a65=9.3,dep=48.4,aging=60.2),
  lf_age=ag5(LF['t5']['ENTIRE COUNTRY']), occ={OCC[k]:v for k,v in sorted(LF['t10']['ENTIRE COUNTRY'].items(),key=lambda x:-x[1])},
  lf_age_trend=dict(y2025={'15-24':9.5,'25-49':60.6,'50+':29.9}, y2015={'15-24':14.8,'25-49':59.3,'50+':25.9}),
  sector_by_age={'15-24 (thanh niên)':dict(nong_lam_thuy_san=24.7,cong_nghiep_xay_dung=39.1,dich_vu=36.2),'Tất cả lao động':dict(nong_lam_thuy_san=26.4,cong_nghiep_xay_dung=33.5,dich_vu=40.2)},
  industry25={'Nông, lâm nghiệp, thủy sản':25.6,'Công nghiệp chế biến, chế tạo':23.8,'Bán buôn, bán lẻ; sửa chữa ô tô, xe máy':15.1,'Xây dựng':8.8,'Lưu trú, ăn uống':6.1,'Vận tải, kho bãi':4.4,'Ngành khác':16.2},
  income25=dict(chung=8.4,nam=9.5,nu=7.2,thanh_thi=10.1,nong_thon=7.3))
SRC=[
 dict(id='dsgk2024',t='Điều tra Dân số và Nhà ở giữa kỳ 2024 – Kết quả chủ yếu (Cục Thống kê), Biểu 1 và Biểu 5, thời điểm 01/4/2024',u='https://www.nso.gov.vn/wp-content/uploads/2024/12/Dieu-tra-Dan-so-giua-ky-2024-31.12-1.pdf',lv='Chính thức'),
 dict(id='ng2025',t='Niên giám Thống kê 2025 (số sơ bộ 2025), biểu 17, 19, 20, 30, 37, 39, 45, 46, 51, 53, 58, 61',u='https://www.nso.gov.vn/',lv='Chính thức'),
 dict(id='lfs2024',t='Báo cáo Điều tra Lao động việc làm 2024 (Cục Thống kê, phát hành 05/2026), Biểu 2.5, 2.7, phụ lục Table 5 và Table 10 (theo vùng)',u='https://www.nso.gov.vn/wp-content/uploads/2026/05/01-Sach-Bao-cao-lao-dong-viec-lam-2024.pdf',lv='Chính thức'),
 dict(id='giahoa',t='Xu hướng già hóa dân số nhanh ở Việt Nam: thực trạng và giải pháp (Cục Thống kê, 01/2025)',u='https://www.nso.gov.vn/du-lieu-va-so-lieu-thong-ke/2025/01/xu-huong-gia-hoa-dan-so-nhanh-o-viet-nam-thuc-trang-va-giai-phap/',lv='Chính thức')]
NOTE=('Tỉnh mới gộp từ nhiều tỉnh cũ: số tuyệt đối cộng dồn; tỷ lệ là ước tính bình quân gia quyền (cơ cấu tuổi theo dân số 01/4/2024, chỉ số già hóa theo số trẻ 0-14 tuổi, '
 'tỷ số giới tính tính lại từ số nam, nữ; TFR, tuổi thọ, di cư theo dân số 2025; đào tạo theo lực lượng lao động; phi chính thức theo lao động có việc làm). '
 'Cơ cấu tuổi của lực lượng lao động, nghề nghiệp và ngành (nông – công nghiệp – dịch vụ) chỉ công bố theo 6 vùng: tỉnh nhận giá trị vùng (gia quyền theo lao động nếu tỉnh gộp từ 2 vùng). '
 'Bảng chéo độ tuổi × ngành chỉ có cấp cả nước cho nhóm 15-24 tuổi; cấp tỉnh: chưa có.')
json.dump(dict(asOf='2026-12-06',note=NOTE,src=SRC,nat=NAT,prov=out),open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
for n,v in list(out.items())[:3]+[('TP. Hồ Chí Minh',out['TP. Hồ Chí Minh']),('Lâm Đồng',out['Lâm Đồng'])]: print(n,json.dumps(v,ensure_ascii=False)[:700])
print([ (n,v['miss']) for n,v in out.items() if v['miss']])
print(sum(v['pop24'] for v in out.values()))
