# Mo mot cua so dong lenh, chay phien agent that, roi chup dung cua so do (khong chup man hinh).
param([string]$Python = 'D:\cong-cu\kiem\Scripts\python.exe', [string]$Ma = 'chay_that.py')
$goc = $PSScriptRoot; $anh = Join-Path $goc 'anh-goi-skill.png'; $dau = Join-Path $env:TEMP 's01-xong.txt'
if (Test-Path $dau) { Remove-Item $dau }
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public class CuaSo {
  [StructLayout(LayoutKind.Sequential)] public struct R { public int L, T, Rr, B; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr FindWindow(string c, string t);
}
'@
[void][CuaSo]::SetProcessDPIAware()
$lenh = "/k chcp 65001 >nul & mode con cols=132 lines=50 & title S01& cd /d `"$goc`" & `"$Python`" $Ma & echo xong > `"$dau`""
$p = Start-Process conhost.exe -ArgumentList "cmd.exe $lenh" -PassThru
$han = (Get-Date).AddSeconds(150)
while (-not (Test-Path $dau) -and (Get-Date) -lt $han) { Start-Sleep -Milliseconds 700 }
Start-Sleep -Seconds 1; $p.Refresh(); $h = [CuaSo]::FindWindow('ConsoleWindowClass', 'S01')
if ($h -eq [IntPtr]::Zero) { 'khong thay cua so'; Stop-Process -Id $p.Id; exit 1 }
$r = New-Object CuaSo+R; [void][CuaSo]::GetWindowRect($h, [ref]$r)
$b = New-Object Drawing.Bitmap ($r.Rr - $r.L), ($r.B - $r.T)
$g = [Drawing.Graphics]::FromImage($b); $dc = $g.GetHdc(); $ok = [CuaSo]::PrintWindow($h, $dc, 2); $g.ReleaseHdc($dc)
$b.Save($anh); "chup: $ok, $($b.Width)x$($b.Height), xong: $(Test-Path $dau)"
Stop-Process -Id $p.Id
