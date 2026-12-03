# Bài giới thiệu KuBen_QC (slide động)

`KuBen_QC_gioi_thieu.pptx`: 12 slide, phong cách Executive Cinematic 3D, chuyển cảnh Morph, hiệu ứng theo lớp, có ghi chú người trình bày và 5 điểm dừng thảo luận (slide 5, 6, 8, 10, 11).

Mở bằng PowerPoint 2019 hoặc 365, bấm **F5** để xem hiệu ứng. Bấm **Alt+F5** để mở Presenter View và xem ghi chú. Các bản PowerPoint cũ hơn sẽ dùng chuyển cảnh Fade thay cho Morph.

Dựng lại (cần Node.js và Python):
```
npm install pptxgenjs sharp
node build.js
python3 post.py KuBen_QC_gioi_thieu_tho.pptx plan.json KuBen_QC_gioi_thieu.pptx
```
- `fx3d.js`: vẽ khối 3D gồm thẻ, chevron, bánh răng, vòng tròn, lục giác, ống, sóng, quạt.
- `build.js`: nội dung và bố cục từng slide, ghi kế hoạch hiệu ứng ra `plan.json`.
- `post.py`: gắn hiệu ứng PowerPoint gốc (p:timing) và chuyển cảnh Morph.
