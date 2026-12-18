# Runs type-il.ps1 against a fake WPLSoft. Prints JSON. Used by test_type_il.py.
param([string]$Script, [string]$IlFile, [string]$Case)
. $Script
$items = [string[]]@(Get-Instructions $IlFile)
$w = @{ Open = $false; Error = $false; Other = $false; Text = 'NOP'; Rows = @(); Keys = 0; Esc = $false }
$driver = @{
    Window = { if ($w.Other) { 99 } elseif ($w.Error) { 3 } elseif ($w.Open) { 2 } else { 1 } }
    IsWpl  = { -not $w.Other }
    Escape = { $w.Esc }
    Sleep  = { param($ms) }
    Box    = { if ($Case -eq 'unreadable') { '' } else { $w.Text } }
    Keys   = {
        param($k)
        $w.Keys++
        if ($k -eq '{HOME}+{END}') { return }
        if ($k -ne '{ENTER}') {
            $w.Text = $k
            if (($Case -eq 'typo') -and ($w.Rows.Count -eq 2)) { $w.Text = $k.Substring(1) }
            if (($Case -eq 'switch') -and ($w.Rows.Count -eq 2)) { $w.Other = $true }
            if (($Case -eq 'esc') -and ($w.Rows.Count -eq 2)) { $w.Esc = $true }
            return
        }
        if ($w.Open) {
            if (($Case -eq 'refused') -and ($w.Rows.Count -eq 2)) { $w.Error = $true; return }
            $w.Rows += $w.Text; $w.Open = $false; $w.Text = 'NOP'
        }
        elseif ($Case -ne 'nobox') { $w.Open = $true }
    }
}
$r = Send-Instructions $driver $items 0
@{ Done = $r.Done; Error = $r.Error; Checked = $r.Checked; Rows = @($w.Rows); Keys = $w.Keys } | ConvertTo-Json
