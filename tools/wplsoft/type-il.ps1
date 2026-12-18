# Types plc\program.il into WPLSoft's Instruction List, one instruction at a time.
# WPLSoft cannot import a text file. Start it with type-il.bat. Works with the PowerShell in Windows.
#
# For each instruction: Enter (opens the input box), type, read the box back, Enter (accept).
# It stops at the first thing that is not as expected and says which instruction to resume from.
# What it saw is written to type-il.log next to this script.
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

# Types the instructions into the input box that Enter opens.
# Returns @{ Done = <how many were accepted>; Error = <text or ''>; Checked = <read-back worked>;
#            Seen = <the input box could be detected; if not, fixed waits are used> }
function Send-Instructions($Driver, [string[]]$Items, [int]$PauseMs) {
    $main = & $Driver.Window
    $grid = & $Driver.Focus
    $done = 0
    $checked = $true
    $seen = $true
    foreach ($text in $Items) {
        $problem = ''
        $box = $null
        if (& $Driver.Escape) { $problem = 'Stopped with Esc.' }
        elseif (-not (& $Driver.IsWpl)) { $problem = 'WPLSoft is no longer the active window.' }
        elseif ((& $Driver.Window) -ne $main) { $problem = 'WPLSoft is showing another window.' }
        else {
            & $Driver.Enter
            if ($seen) {
                # The box is either its own window or a field inside the main window.
                $opened = Wait-Until $Driver { ((& $Driver.Window) -ne $main) -or ((& $Driver.Focus) -ne $grid) }
                if (-not $opened) {
                    if ($done -eq 0) { $seen = $false; $checked = $false }
                    else { $problem = 'The input box did not open.' }
                }
            }
            if (-not $seen) { & $Driver.Sleep 280 }
        }
        if (-not $problem) {
            & $Driver.Sleep $PauseMs
            $box = & $Driver.Focus
            & $Driver.Note "box open for '$text'"
            if (& $Driver.IsWpl) { & $Driver.Type $text }       # replaces the selected old text
            & $Driver.Sleep $PauseMs
            if ($checked) {
                $want = Get-Plain $text
                $same = Wait-Until $Driver { (Get-Plain (& $Driver.Box)) -eq $want } 1000
                if ((-not $same) -and (& $Driver.IsWpl) -and (& $Driver.Box)) {
                    & $Driver.Note 'text differs, selecting all and typing again'
                    & $Driver.SelectAll
                    & $Driver.Type $text
                    $same = Wait-Until $Driver { (Get-Plain (& $Driver.Box)) -eq $want } 1000
                }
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
            & $Driver.Enter
            if ($seen) {
                $back = Wait-Until $Driver { ((& $Driver.Window) -eq $main) -and ((& $Driver.Focus) -ne $box) }
                if (-not $back) { $problem = 'WPLSoft did not accept it, or it is showing another message.' }
            }
            else {
                & $Driver.Sleep 160
                if ((& $Driver.Window) -ne $main) { $problem = 'WPLSoft is showing another window.' }
            }
        }
        if ($problem) {
            & $Driver.Note "STOPPED at '$text': $problem"
            return @{ Done = $done; Error = $problem; Checked = $checked; Seen = $seen }
        }
        $done++
        & $Driver.Note "accepted '$text'"
        if ($Driver.Progress) { & $Driver.Progress $done $text }
        & $Driver.Sleep $PauseMs
    }
    return @{ Done = $done; Error = ''; Checked = $checked; Seen = $seen }
}

# Waits for a click that brings WPLSoft to the front. Returns $false if Esc is pressed.
function Wait-ForClick($Driver) {
    $hinted = $false
    for ($waited = 0; ; $waited += 20) {
        if (& $Driver.Escape) { return $false }
        if (& $Driver.Clicked) {
            # The window comes to the front a moment after the button goes down.
            if (Wait-Until $Driver { (-not (& $Driver.Clicked)) -and (& $Driver.IsWpl) } 1500) { return $true }
            & $Driver.Say "That click was not in WPLSoft (the active program is '$(& $Driver.Program)'). Still waiting..."
        }
        if (($waited -ge 20000) -and (-not $hinted)) {
            $hinted = $true
            & $Driver.Say 'No click seen yet. If you did click: WPLSoft may be running as administrator.'
            & $Driver.Say 'Then close this window, right-click type-il.bat and choose Run as administrator.'
        }
        & $Driver.Sleep 20
    }
}

function New-WindowsDriver {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class WplWin {
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
    [StructLayout(LayoutKind.Sequential)] public struct GUI {
        public int cbSize; public int flags; public IntPtr hwndActive, hwndFocus, hwndCapture,
        hwndMenuOwner, hwndMoveSize, hwndCaret; public RECT rcCaret; }
    [StructLayout(LayoutKind.Sequential)] struct KEY {
        public ushort vk, scan; public uint flags, time; public IntPtr extra; }
    [StructLayout(LayoutKind.Sequential)] struct MOUSE {
        public int x, y; public uint data, flags, time; public IntPtr extra; }
    [StructLayout(LayoutKind.Explicit)] struct KEYORMOUSE {
        [FieldOffset(0)] public KEY key; [FieldOffset(0)] public MOUSE mouse; }
    [StructLayout(LayoutKind.Sequential)] struct INPUT { public uint type; public KEYORMOUSE u; }
    [DllImport("user32.dll", SetLastError = true)] static extern uint SendInput(uint n, INPUT[] items, int size);
    [DllImport("user32.dll", CharSet = CharSet.Auto)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
    [DllImport("user32.dll", CharSet = CharSet.Auto)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] public static extern short GetAsyncKeyState(int key);
    [DllImport("user32.dll")] static extern bool GetGUIThreadInfo(uint thread, ref GUI info);
    [DllImport("user32.dll", CharSet = CharSet.Auto)] static extern IntPtr SendMessageTimeout(
        IntPtr h, uint msg, IntPtr w, StringBuilder l, uint flags, uint ms, out IntPtr result);
    [DllImport("user32.dll", EntryPoint = "SendMessageTimeoutW")] static extern IntPtr SendMessageTimeoutPtr(
        IntPtr h, uint msg, IntPtr w, IntPtr l, uint flags, uint ms, out IntPtr result);
    public static uint ForegroundPid() { uint pid; GetWindowThreadProcessId(GetForegroundWindow(), out pid); return pid; }
    static void Press(ushort vk, ushort scan, uint flags) {
        INPUT[] items = new INPUT[2];
        for (int i = 0; i < 2; i++) {
            items[i].type = 1; items[i].u.key.vk = vk; items[i].u.key.scan = scan;
            items[i].u.key.flags = flags | (i == 1 ? 2u : 0u);
        }
        if (SendInput(2, items, Marshal.SizeOf(typeof(INPUT))) != 2)
            throw new Exception("Windows refused the key press, error " + Marshal.GetLastWin32Error());
    }
    public static int InputSize() { return Marshal.SizeOf(typeof(INPUT)); }
    public static void Enter() { Press(0x0D, 0, 0); }
    // Sent as characters, not keys, so the keyboard layout does not matter.
    public static void TypeText(string text) {
        foreach (char c in text) { Press(0, c, 4); System.Threading.Thread.Sleep(12); }
    }
    public static IntPtr Focus() {
        uint pid; uint thread = GetWindowThreadProcessId(GetForegroundWindow(), out pid);
        GUI info = new GUI(); info.cbSize = Marshal.SizeOf(typeof(GUI));
        return GetGUIThreadInfo(thread, ref info) ? info.hwndFocus : IntPtr.Zero;
    }
    public static string FocusedText() {
        IntPtr h = Focus(); if (h == IntPtr.Zero) return "";
        StringBuilder text = new StringBuilder(256); IntPtr result;
        SendMessageTimeout(h, 0x000D, (IntPtr)text.Capacity, text, 2, 500, out result);
        return text.ToString();
    }
    public static void SelectAll() {
        IntPtr h = Focus(); IntPtr result;
        if (h != IntPtr.Zero) SendMessageTimeoutPtr(h, 0x00B1, IntPtr.Zero, (IntPtr)(-1), 2, 500, out result);
    }
    static string Name(IntPtr h) {
        StringBuilder c = new StringBuilder(128), t = new StringBuilder(128);
        GetClassName(h, c, 128); GetWindowText(h, t, 128);
        return c + " \"" + t + "\"";
    }
    public static string Describe() {
        return "window " + Name(GetForegroundWindow()) + ", focus " + Name(Focus()) + ", text \"" + FocusedText() + "\"";
    }
}
'@
    return @{
        Window    = { [WplWin]::GetForegroundWindow().ToInt64() }
        Focus     = { [WplWin]::Focus().ToInt64() }
        Program   = { (Get-Process -Id ([WplWin]::ForegroundPid()) -ErrorAction SilentlyContinue).ProcessName }
        IsWpl     = { (Get-Process -Id ([WplWin]::ForegroundPid()) -ErrorAction SilentlyContinue).ProcessName -like '*wpl*' }
        Enter     = { [WplWin]::Enter() }
        Type      = { param($t) [WplWin]::TypeText($t) }
        SelectAll = { [WplWin]::SelectAll() }
        Box       = { [WplWin]::FocusedText() }
        Escape    = { ([WplWin]::GetAsyncKeyState(0x1B) -band 0x8001) -ne 0 }
        Clicked   = { ([WplWin]::GetAsyncKeyState(0x01) -band 0x8000) -ne 0 }
        Sleep     = { param($ms) Start-Sleep -Milliseconds $ms }
        Say       = { param($t) Write-Host $t; Add-Content -LiteralPath $script:log -Value $t }
        Note      = { param($t) Add-Content -LiteralPath $script:log -Value "$t | $([WplWin]::Describe())" }
        Progress  = { param($n, $t) Write-Host ("  {0,4}  {1}" -f ($script:first + $n - 1), $t) }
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

$script:log = Join-Path $PSScriptRoot 'type-il.log'
Set-Content -LiteralPath $script:log -Value "From $From to $last, Windows $([Environment]::OSVersion.Version), PowerShell $($PSVersionTable.PSVersion)"
$driver = New-WindowsDriver
Write-Host ''
Write-Host "Next: $($all[$From - 1])"
Write-Host 'Click ONCE on the line in WPLSoft where this instruction belongs, then do not touch the'
Write-Host 'mouse or keyboard. Hold Esc to stop.'
[void](& $driver.Escape)     # forget any earlier Esc
Start-Sleep -Milliseconds 300
if (-not (Wait-ForClick $driver)) { Write-Host 'Cancelled.'; exit 1 }
Write-Host 'WPLSoft found, typing...'
Start-Sleep -Milliseconds 500
& $driver.Note "start, program $(& $driver.Program)"

$result = Send-Instructions $driver ([string[]]$all[($From - 1)..($last - 1)]) $PauseMs
$next = $From + $result.Done
Write-Host ''
if (-not $result.Seen) { Write-Host 'NOTE: the input box could not be detected, so this used fixed waits. A line can be missing.' }
if (-not $result.Checked) { Write-Host 'NOTE: the input box could not be read back, so check every line by eye.' }
if ($result.Error) {
    Write-Host "STOPPED: $($result.Error)"
    Write-Host "Last accepted: number $($next - 1). Now at number ${next}: $($all[$next - 1])"
    Write-Host "Check what WPLSoft shows on that line, then run this again from number $next."
    Write-Host "Details are in $script:log"
    exit 1
}
Write-Host "Done: typed numbers $From to $($next - 1) of $($all.Count)."
if ($next -le $all.Count) { Write-Host "Check them in WPLSoft, then run this again from number $next." }
