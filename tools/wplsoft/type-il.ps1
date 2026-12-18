# Types plc\program.il into WPLSoft's Instruction List, one instruction at a time.
# WPLSoft cannot import a text file. Start it with type-il.bat. Works with the PowerShell in Windows.
#
# For each instruction: Enter (opens the input box), type, read the box back, Enter (accept).
# It stops at the first thing that is not as expected and says which instruction to resume from.
param(
    [string]$Program = '',
    [int]$From = 0,          # first instruction to type (1 = the top); 0 = ask
    [int]$Count = -1,        # how many to type; 0 = all the rest; -1 = ask
    [int]$PauseMs = 60,      # raise this if WPLSoft is slow
    [switch]$List            # only print the numbered instructions
)

function Get-Instructions([string]$Path) {
    foreach ($line in (Get-Content -LiteralPath $Path)) {
        $text = (($line -split ';')[0].Trim()) -replace '\s+', ' '
        if ($text) { $text }
    }
}

function Wait-Until($Driver, [scriptblock]$Condition, [int]$TimeoutMs = 3000) {
    for ($waited = 0; $waited -le $TimeoutMs; $waited += 20) {
        if (& $Condition) { return $true }
        & $Driver.Sleep 20
    }
    return $false
}

function Get-Plain([string]$Text) { return ($Text -replace '\s+', '').ToUpperInvariant() }

# Returns @{ Done = <how many were accepted>; Error = <text or ''>; Checked = <read-back worked> }
function Send-Instructions($Driver, [string[]]$Items, [int]$PauseMs) {
    $main = & $Driver.Window
    $done = 0
    $checked = $true
    foreach ($text in $Items) {
        $problem = ''
        if (& $Driver.Escape) { $problem = 'Stopped with Esc.' }
        elseif ((& $Driver.Window) -ne $main) { $problem = 'WPLSoft is no longer the active window.' }
        else {
            & $Driver.Keys '{ENTER}'
            $opened = Wait-Until $Driver { ((& $Driver.Window) -ne $main) -and (& $Driver.IsWpl) }
            if (-not $opened) { $problem = 'The input box did not open.' }
        }
        if (-not $problem) {
            & $Driver.Sleep $PauseMs
            & $Driver.Keys '{HOME}+{END}'
            & $Driver.Keys $text
            & $Driver.Sleep $PauseMs
            if ($checked) {
                $want = Get-Plain $text
                $same = Wait-Until $Driver { (Get-Plain (& $Driver.Box)) -eq $want } 1000
                if (-not $same) {
                    $got = & $Driver.Box
                    if (($done -eq 0) -and (-not $got)) { $checked = $false }
                    else { $problem = "The input box shows '$got' instead of '$text'. Press Esc in WPLSoft to close it." }
                }
            }
        }
        if ((-not $problem) -and ((& $Driver.Escape) -or (-not (& $Driver.IsWpl)))) {
            $problem = 'Stopped before accepting this instruction.'
        }
        if (-not $problem) {
            & $Driver.Keys '{ENTER}'
            $back = Wait-Until $Driver { (& $Driver.Window) -eq $main }
            if (-not $back) { $problem = 'WPLSoft did not accept it, or it is showing another message.' }
        }
        if ($problem) { return @{ Done = $done; Error = $problem; Checked = $checked } }
        $done++
        if ($Driver.Progress) { & $Driver.Progress $done $text }
        & $Driver.Sleep $PauseMs
    }
    return @{ Done = $done; Error = ''; Checked = $checked }
}

function New-WindowsDriver {
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class WplWin {
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
    [StructLayout(LayoutKind.Sequential)] public struct GUI {
        public int cbSize; public int flags; public IntPtr hwndActive, hwndFocus, hwndCapture,
        hwndMenuOwner, hwndMoveSize, hwndCaret; public RECT rcCaret; }
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int key);
    [DllImport("user32.dll")] static extern bool GetGUIThreadInfo(uint thread, ref GUI info);
    [DllImport("user32.dll", CharSet = CharSet.Auto)] static extern IntPtr SendMessageTimeout(
        IntPtr h, uint msg, IntPtr w, StringBuilder l, uint flags, uint ms, out IntPtr result);
    public static uint ForegroundPid() { uint pid; GetWindowThreadProcessId(GetForegroundWindow(), out pid); return pid; }
    public static string FocusedText() {
        uint pid; uint thread = GetWindowThreadProcessId(GetForegroundWindow(), out pid);
        GUI info = new GUI(); info.cbSize = Marshal.SizeOf(typeof(GUI));
        if (!GetGUIThreadInfo(thread, ref info) || info.hwndFocus == IntPtr.Zero) return "";
        StringBuilder text = new StringBuilder(256); IntPtr result;
        SendMessageTimeout(info.hwndFocus, 0x000D, (IntPtr)text.Capacity, text, 2, 500, out result);
        return text.ToString();
    }
}
'@
    return @{
        Window   = { [WplWin]::GetForegroundWindow().ToInt64() }
        IsWpl    = { $p = Get-Process -Id ([WplWin]::ForegroundPid()) -ErrorAction SilentlyContinue
                     [bool]($p -and ($p.ProcessName -like '*wpl*')) }
        Keys     = { param($k) [System.Windows.Forms.SendKeys]::SendWait($k) }
        Box      = { [WplWin]::FocusedText() }
        Escape   = { ([WplWin]::GetAsyncKeyState(0x1B) -band 0x8001) -ne 0 }
        Clicked  = { ([WplWin]::GetAsyncKeyState(0x01) -band 0x8000) -ne 0 }
        Sleep    = { param($ms) Start-Sleep -Milliseconds $ms }
        Progress = { param($n, $t) Write-Host ("  {0,4}  {1}" -f ($script:first + $n - 1), $t) }
    }
}

if ($MyInvocation.InvocationName -eq '.') { return }   # loaded by the tests

if (-not $Program) { $Program = Join-Path $PSScriptRoot '..\..\plc\program.il' }
$all = @(Get-Instructions $Program)
if ($List) {
    for ($i = 0; $i -lt $all.Count; $i++) { '{0,4}  {1}' -f ($i + 1), $all[$i] }
    exit 0
}

Write-Host "$($all.Count) instructions in $Program"
if ($From -lt 1) { $a = Read-Host 'Start at instruction number [1]'; $From = if ($a) { [int]$a } else { 1 } }
if ($Count -lt 0) { $a = Read-Host 'How many to type? Try 5 first. [all the rest]'; $Count = if ($a) { [int]$a } else { 0 } }
if (($From -lt 1) -or ($From -gt $all.Count)) { Write-Host "There is no instruction $From."; exit 1 }
$last = if ($Count -le 0) { $all.Count } else { [Math]::Min($all.Count, $From + $Count - 1) }
$script:first = $From

$driver = New-WindowsDriver
Write-Host ''
Write-Host "Next: $($all[$From - 1])"
Write-Host 'Click ONCE on the line in WPLSoft where this instruction belongs, then do not touch the'
Write-Host 'mouse or keyboard. Hold Esc to stop.'
while (-not ((& $driver.Clicked) -and (& $driver.IsWpl))) { Start-Sleep -Milliseconds 20 }
while (& $driver.Clicked) { Start-Sleep -Milliseconds 20 }
Start-Sleep -Milliseconds 800
[void](& $driver.Escape)     # forget any earlier Esc

$result = Send-Instructions $driver ([string[]]$all[($From - 1)..($last - 1)]) $PauseMs
$next = $From + $result.Done
Write-Host ''
if (-not $result.Checked) { Write-Host 'NOTE: the input box could not be read back, so check every line by eye.' }
if ($result.Error) {
    Write-Host "STOPPED: $($result.Error)"
    Write-Host "Last accepted: number $($next - 1). Now at number ${next}: $($all[$next - 1])"
    Write-Host "Check what WPLSoft shows on that line, then run this again from number $next."
    exit 1
}
Write-Host "Done: typed numbers $From to $($next - 1) of $($all.Count)."
if ($next -le $all.Count) { Write-Host "Check them in WPLSoft, then run this again from number $next." }
