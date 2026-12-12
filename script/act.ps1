Add-Type -AssemblyName System.Windows.Forms,System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W {
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y);
 [DllImport("user32.dll")] public static extern void mouse_event(uint f,uint x,uint y,int d,UIntPtr e);
}
"@
[W]::SetProcessDPIAware() | Out-Null
foreach ($l in Get-Content C:\Users\HP\act.txt) {
  $t = $l -split ' ', 2
  switch ($t[0]) {
    'click'  { $c = $t[1] -split ' '; [W]::SetCursorPos([int]$c[0],[int]$c[1]); Start-Sleep -m 150; [W]::mouse_event(2,0,0,0,[UIntPtr]::Zero); [W]::mouse_event(4,0,0,0,[UIntPtr]::Zero) }
    'dclick' { $c = $t[1] -split ' '; [W]::SetCursorPos([int]$c[0],[int]$c[1]); Start-Sleep -m 150; 1..2 | % { [W]::mouse_event(2,0,0,0,[UIntPtr]::Zero); [W]::mouse_event(4,0,0,0,[UIntPtr]::Zero); Start-Sleep -m 80 } }
    'wheel'  { $c = $t[1] -split ' '; [W]::SetCursorPos([int]$c[0],[int]$c[1]); [W]::mouse_event(0x800,0,0,[int]$c[2],[UIntPtr]::Zero) }
    'keys'   { [System.Windows.Forms.SendKeys]::SendWait($t[1]) }
    'sleep'  { Start-Sleep -m ([int]$t[1]) }
  }
  Start-Sleep -m 200
}
Start-Sleep -m 800
$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
$bmp.Save("C:\Users\HP\shot.png", [System.Drawing.Imaging.ImageFormat]::Png)
