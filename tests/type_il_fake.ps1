# Runs type-il.ps1 against a fake WPLSoft. Prints JSON. Used by test_type_il.py.
param([string]$Script, [string]$IlFile, [string]$Case)
. $Script
$items = [string[]]@(Get-Instructions $IlFile)
$w = @{ Open = $false; Error = $false; Other = $false; Text = 'NOP'; Rows = @(); Keys = 0; Esc = $false
        Selected = $true; Tries = 0; Tick = 0; Said = @() }
$third = { $w.Rows.Count -eq 2 }
$driver = @{
    Window    = { if ($w.Other) { 99 } elseif ($w.Error) { 3 } elseif ($w.Open -and ($Case -notin 'inline', 'hidden')) { 2 } else { 1 } }
    Focus     = { if ($w.Other) { 990 } elseif ($w.Error) { 30 } elseif ($w.Open -and ($Case -ne 'hidden')) { 20 } else { 10 } }
    Program   = { 'explorer' }
    IsWpl     = { if ($Case -like 'click*') { $w.Tick -ge 10 } else { -not $w.Other } }
    Escape    = { $w.Esc }
    Clicked   = { if ($Case -eq 'click-missed') { $w.Tick -in 1, 2 } else { ($Case -eq 'click') -and ($w.Tick -eq 3) } }
    Sleep     = { param($ms) $w.Tick++ ; if (($Case -eq 'click-none') -and ($w.Tick -gt 1500)) { $w.Esc = $true } }
    Say       = { param($t) $w.Said += $t }
    Note      = { param($t) }
    SelectAll = { $w.Selected = $true }
    Box       = { if ($Case -in 'unreadable', 'hidden') { '' } else { $w.Text } }
    Type      = {
        param($t)
        $w.Keys++; $w.Tries++
        if (-not $w.Open) { return }
        if (($Case -eq 'unselected') -and ($w.Tries -eq 1)) { $w.Selected = $false }
        if ($w.Selected) { $w.Text = $t } else { $w.Text += $t }
        $w.Selected = $false
        if (($Case -eq 'typo') -and (& $third)) { $w.Text = $t.Substring(1) }
        if (($Case -eq 'switch') -and (& $third)) { $w.Other = $true }
        if (($Case -eq 'esc') -and (& $third)) { $w.Esc = $true }
    }
    Enter     = {
        $w.Keys++
        if ($w.Open) {
            if (($Case -eq 'refused') -and (& $third)) { $w.Error = $true; return }
            $w.Rows += $w.Text; $w.Open = $false; $w.Text = 'NOP'; $w.Selected = $true; $w.Tries = 0
        }
        elseif (($Case -ne 'nobox') -or (-not (& $third))) { $w.Open = $true }
    }
}
if ($Case -like 'click*') {
    @{ Found = (Wait-ForClick $driver); Said = @($w.Said) } | ConvertTo-Json
    return
}
$r = Send-Instructions $driver $items 0
@{ Done = $r.Done; Error = $r.Error; Checked = $r.Checked; Seen = $r.Seen; Rows = @($w.Rows); Keys = $w.Keys } | ConvertTo-Json
