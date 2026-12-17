# Post a key press to a process's main window (background, no focus change).
# Usage: send_key.ps1 -ProcessId 1234 -Vk 0x0D [-HoldMs 80]
param([int]$ProcessId, [int]$Vk, [int]$HoldMs = 80)
Add-Type @"
using System; using System.Runtime.InteropServices;
public static class Keys { [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l); }
"@
$h = (Get-Process -Id $ProcessId).MainWindowHandle
[void][Keys]::PostMessage($h, 0x100, [IntPtr]$Vk, [IntPtr]1)
Start-Sleep -Milliseconds $HoldMs
[void][Keys]::PostMessage($h, 0x101, [IntPtr]$Vk, [IntPtr]0xC0000001)
