# Cài kỹ năng "ve-ban-ve-ket-cau" cho Claude Code trên Windows.
# Cách chạy: bấm đúp file cai_dat.bat (cùng thư mục).
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

function Dung($thongBao) {
    Write-Host ""
    Write-Host $thongBao -ForegroundColor Red
    Read-Host "Bấm Enter để đóng"
    exit 1
}

Write-Host "== Cài kỹ năng vẽ bản vẽ kết cấu cho Claude Code ==" -ForegroundColor Cyan
$goc   = Split-Path -Parent $PSScriptRoot
$nguon = Join-Path $goc ".claude\skills\ve-ban-ve-ket-cau"
$dich  = Join-Path $env:USERPROFILE ".claude\skills\ve-ban-ve-ket-cau"

if (-not (Test-Path (Join-Path $nguon "SKILL.md"))) {
    Dung "LỖI: không thấy $nguon\SKILL.md. Hãy giải nén đủ file zip (thư mục .claude là thư mục ẩn)."
}

# 1. Chép skill (sao lưu bản cũ nếu có, không ghi đè)
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dich) | Out-Null
if (Test-Path $dich) {
    $thuMucSaoLuu = Join-Path $env:USERPROFILE ".claude\skills-sao-luu"
    New-Item -ItemType Directory -Force -Path $thuMucSaoLuu | Out-Null
    $bak = Join-Path $thuMucSaoLuu ("ve-ban-ve-ket-cau-" + (Get-Date -Format "yyyyMMddHHmmss"))
    Move-Item $dich $bak
    Write-Host "Đã sao lưu bản cũ: $bak"
}
Copy-Item $nguon $dich -Recurse
Write-Host "[1/3] Đã chép skill vào $dich" -ForegroundColor Green

# 2. Tìm Python 3
$py = $null
foreach ($ung in @("py", "python", "python3")) {
    $lenh = Get-Command $ung -ErrorAction SilentlyContinue
    if ($lenh -and $lenh.Source -notlike "*WindowsApps*") { $py = $ung; break }
}
if (-not $py) {
    Dung "LỖI: chưa có Python 3. Tải miễn phí tại https://www.python.org/downloads/ (nhớ tick 'Add python.exe to PATH') rồi chạy lại cai_dat.bat."
}
$pyArgs = @()
if ($py -eq "py") { $pyArgs = @("-3") }

& $py @pyArgs -m pip install --user --quiet ezdxf matplotlib imageio-ffmpeg
if ($LASTEXITCODE -ne 0) { Dung "LỖI: cài thư viện Python không thành công (kiểm tra mạng Internet)." }
Write-Host "[2/3] Đã cài thư viện ezdxf, matplotlib, imageio-ffmpeg" -ForegroundColor Green

# 3. Chạy thử: vẽ hố ga mẫu rồi tự rà soát
$tmp = Join-Path $env:TEMP ("kiem_tra_skill_" + (Get-Date -Format "yyyyMMddHHmmss"))
& $py @pyArgs (Join-Path $dich "scripts\ve_ho_ga.py") --ten THU --thu-muc $tmp | Out-Null
& $py @pyArgs (Join-Path $dich "scripts\kiem_tra_ban_ve.py") (Join-Path $tmp "THU_NHAP.dxf") --ty-le 25 `
    --bang-thep (Join-Path $tmp "THU_thong_ke_thep.csv") | Out-Null
if ($LASTEXITCODE -ne 0) { Dung "[3/3] CẢNH BÁO: chạy thử chưa đạt. Chụp màn hình này gửi Claude." }
Remove-Item $tmp -Recurse -Force
Write-Host "[3/3] Chạy thử: vẽ hố ga mẫu + tự rà soát ĐẠT" -ForegroundColor Green

Write-Host ""
Write-Host "XONG. Mở Claude Code và gõ:  /ve-ban-ve-ket-cau" -ForegroundColor Cyan
Read-Host "Bấm Enter để đóng"
