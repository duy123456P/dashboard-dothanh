# Kết nối Claude với AutoCAD / Revit qua MCP

MCP (Model Context Protocol) là "cổng kết nối" cho phép Claude gọi lệnh trong phần mềm CAD. Phần mềm phải chạy trên **máy Windows của kỹ sư**. Phiên Claude trên cloud không chạy được AutoCAD, nên khi làm trên cloud thì dùng đường DXF headless (ezdxf).

Bảng dưới ghi hiện trạng các repo ngày 16/11/2026. Tất cả đều là mã nguồn mở, cần đọc README và thử trên **bản sao** trước khi dùng cho dự án thật.

## AutoCAD và CAD 2D

| Repo | ★ | Phù hợp khi | Ghi chú |
|---|---:|---|---|
| [U-C4N/Autocad-MCP](https://github.com/U-C4N/Autocad-MCP) (`pip install autocad-mcp-pro`) | 305 | AutoCAD bản đầy đủ (COM) hoặc headless | ⭐ Nhiều công cụ nhất (257). Có `READ_ONLY`, `TOOL_ALLOWLIST/DENYLIST`, chạy thử (dry run), nhật ký thao tác, công cụ QA. Mở DWG headless qua ODA File Converter |
| [puran-water/autocad-mcp](https://github.com/puran-water/autocad-mcp) | 655 | AutoCAD **LT 2024+** | Điều khiển qua AutoLISP, kèm backend ezdxf headless. Có quy trình "qualify" trên bản vẽ nháp trước khi dùng thật |
| [andyluu98/vn-autocad-claude](https://github.com/andyluu98/vn-autocad-claude) | 13 | Người dùng Việt, AutoCAD/LT 2024+ | Bản fork của puran-water, thân thiện tiếng Việt, hỗ trợ AutoCAD for Mac |
| [AnCode666/multiCAD-mcp](https://github.com/AnCode666/multiCAD-mcp) | 186 | **ZWCAD, GstarCAD**, BricsCAD, AutoCAD | Hợp với các công ty dùng ZWCAD hoặc GstarCAD (phổ biến ở VN) |

Cấu hình cho Claude Code trên máy Windows (ví dụ với U-C4N):

```powershell
pip install autocad-mcp-pro
claude mcp add autocad -- autocad-mcp-pro
```

Khi chỉ rà soát bản vẽ, đặt biến môi trường `READ_ONLY=1` để server từ chối mọi lệnh ghi. Tên biến và lệnh chạy chính xác cần xem README của từng repo.

## Revit (mô hình 3D, lồng thép 3D, dựng lại công trình)

| Repo | ★ | Ghi chú |
|---|---:|---|
| [mcp-servers-for-revit/mcp-servers-for-revit](https://github.com/mcp-servers-for-revit/mcp-servers-for-revit) | 450 | ⭐ Phổ biến nhất. Revit 2020–2026. Gồm MCP server (Node) và add-in (C#) |
| [Sam-AEC/aec-model-bridge](https://github.com/Sam-AEC/aec-model-bridge) | 124 | ⭐ **Mặc định chặn ghi, phải duyệt kế hoạch** trước khi sửa mô hình. Hợp với nguyên tắc "kỹ sư nắm quyền". Bản dev, chưa phát hành chính thức |
| [bimwright/rvt-mcp](https://github.com/bimwright/rvt-mcp) | 133 | Revit 2022–2027, có README tiếng Việt, có bộ cài cho Claude Code (`-Client claude`) |

**Dựng lại mô hình và đối chiếu với tệp gốc** (ví dụ tòa nhà 25 tầng, hơn 1.700 tấm kính):
1. Đọc tệp gốc ở chế độ chỉ đọc, xuất danh sách đối tượng (loại, ID, tọa độ, kích thước).
2. Dựng trên bản sao.
3. Đối chiếu từng đối tượng: số lượng phải bằng nhau, độ lệch tọa độ trong dung sai, không thiếu và không thừa.
4. Báo cáo cho kỹ sư.

## Thứ tự triển khai đề xuất

1. Chốt `quy_chuan.json` và block khung tên của công ty.
2. Cài một server AutoCAD: U-C4N nếu dùng AutoCAD bản đầy đủ, multiCAD nếu dùng ZWCAD hoặc GstarCAD.
3. Thử vẽ lại một cấu kiện đã có bản vẽ gốc. Chạy `kiem_tra_ban_ve.py --khoi-luong-goc` để chứng minh khối lượng thép không đổi.
4. Mở rộng sang Revit khi cần 3D.
