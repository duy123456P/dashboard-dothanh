# Kết nối Claude với phần mềm vẽ qua MCP: bộ công cụ 100% MIỄN PHÍ

MCP (Model Context Protocol) là "cổng kết nối" để Claude gọi lệnh trong phần mềm vẽ.

**Nguyên tắc chọn công cụ:**
- phần mềm vẽ miễn phí và mã nguồn mở;
- MCP server miễn phí;
- ưu tiên repo nhiều sao nhất trên GitHub.

Số sao và giấy phép ghi trong tài liệu này được kiểm tra ngày 16/11/2026.

> ⚠️ AutoCAD và Revit là phần mềm **trả phí**. Các MCP server cho AutoCAD/Revit tuy miễn phí nhưng vẫn cần bản quyền phần mềm, nên **không** nằm trong bộ chính. Chỉ dùng khi công ty đã có sẵn bản quyền (xem cuối trang).

## Bộ chính (miễn phí hoàn toàn)

| Việc | Phần mềm (miễn phí) | MCP / thư viện | ★ | Giấy phép |
|---|---|---|---:|---|
| **Vẽ 2D, xuất DXF** (mở được bằng mọi phần mềm CAD) | — (chạy không cần giao diện) | [mozman/ezdxf](https://github.com/mozman/ezdxf) | 1.531 | MIT |
| **Xem, sửa 2D, in PDF** | [LibreCAD](https://github.com/LibreCAD/LibreCAD) | — | 6.602 | GPL |
| **Mô hình 3D, lồng thép 3D, BIM** | [FreeCAD](https://github.com/FreeCAD/FreeCAD) (có sẵn bàn làm việc BIM và cốt thép) | [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp) | 35.503 / 3.360 | LGPL / MIT |
| **Dựng 3D, phối cảnh, BIM chuẩn IFC** | [Blender](https://www.blender.org) + add-on Bonsai ([IfcOpenShell](https://github.com/IfcOpenShell/IfcOpenShell)) | [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) | 34.618 / 2.958 | MIT / LGPL |
| **Dựng nhanh khối công trình trên trình duyệt** | [Pascal Editor](https://github.com/pascalorg/editor) | MCP có sẵn (`pascal mcp connect`, chạy cục bộ, không cần tài khoản) | 25.547 | MIT |

**Đổi DWG sang DXF:** LibreCAD mở được nhiều bản DWG. Nếu không mở được, dùng **ODA File Converter**: phần mềm miễn phí nhưng không phải mã nguồn mở, tải tại opendesign.com.

## Cách dùng theo từng việc

**1. Vẽ bộ bản vẽ 2D (hố ga, bể, dầm…):** Claude sinh DXF bằng ezdxf theo `quy_chuan.json`, giống script `ve_dam_mau.py`. Sau đó:
- chạy `kiem_tra_ban_ve.py` để tự rà soát;
- kỹ sư mở file bằng LibreCAD (hoặc AutoCAD nếu có) để duyệt và in.

Cách này chạy được cả trên cloud, không cần cài phần mềm vẽ.

**2. Lồng thép 3D:** FreeCAD có sẵn công cụ cốt thép (BIM → Reinforcement).

```bash
git clone https://github.com/neka-nat/freecad-mcp.git
# Copy thư mục addon/FreeCADMCP vào thư mục Mod của FreeCAD, khởi động lại FreeCAD,
# chọn workbench "MCP Addon" rồi bấm "Start RPC Server"
claude mcp add freecad -- uvx freecad-mcp
```

Claude sẽ điều khiển FreeCAD: dựng cấu kiện, đặt thép theo số liệu, rồi xuất hình 3D và IFC.

**3. Dựng lại công trình và đối chiếu với tệp gốc** (ví dụ tòa nhà nhiều tầng, hàng nghìn tấm kính):
- Đọc tệp IFC gốc bằng IfcOpenShell ở chế độ chỉ đọc.
- Dựng lại trong Blender/Bonsai hoặc FreeCAD trên **bản sao**.
- Đối chiếu từng đối tượng: số lượng bằng nhau, tọa độ lệch trong dung sai.
- Báo cáo cho kỹ sư.

```bash
claude mcp add blender -- uvx mcp-for-blender
```

## An toàn khi dùng MCP

- Chỉ làm trên **bản sao hoặc bản nháp**. Không mở trực tiếp file gốc của dự án để sửa.
- Mọi lệnh lưu bản chính thức phải được kỹ sư xác nhận (xem SKILL.md, mục 0).
- `mcp-for-blender` và `freecad-mcp` cho phép chạy mã Python tùy ý trong phần mềm. Chỉ dùng trên máy làm việc, không mở file lạ cùng lúc.

## Chỉ dùng khi công ty đã có bản quyền AutoCAD hoặc Revit

| Phần mềm | MCP miễn phí nhiều sao nhất | ★ | Giấy phép |
|---|---|---:|---|
| AutoCAD LT 2024+ | [puran-water/autocad-mcp](https://github.com/puran-water/autocad-mcp) | 655 | MIT |
| AutoCAD bản đầy đủ | [U-C4N/Autocad-MCP](https://github.com/U-C4N/Autocad-MCP) | 305 | MIT |
| ZWCAD, GstarCAD, BricsCAD | [AnCode666/multiCAD-mcp](https://github.com/AnCode666/multiCAD-mcp) | 186 | Apache-2.0 |
| Revit | [mcp-servers-for-revit/mcp-servers-for-revit](https://github.com/mcp-servers-for-revit/mcp-servers-for-revit) | 450 | MIT |
