# ==============================================================================
# Mahabharat Studio - True DPI-Aware 3-Panel Vertical Layout Snapper
#
# Default: 3 Vertical Columns Side-by-Side across full 1920x1020 physical screen:
#   - Left Column   : Claude Desktop (Anthropic Pro - Min Clamped)
#   - Center Column : Antigravity IDE (Gemini #1 - Creative Lead / Code)
#   - Right Column  : Standalone Antigravity (Gemini #2 - QA Lead)
# ==============================================================================

param(
    [ValidateSet("Columns3", "SnapGrid", "ClaudeMainGrid")]
    [string]$Layout = "Columns3"
)

if (-not ([System.Management.Automation.PSTypeName]'StudioSnap').Type) {
    $csharpSource = @"
using System;
using System.Runtime.InteropServices;
using System.Text;
using System.Collections.Generic;

public class StudioSnap {
    [DllImport("user32.dll")]
    public static extern bool SetProcessDpiAwarenessContext(IntPtr dpiContext);

    [DllImport("user32.dll")]
    public static extern bool SystemParametersInfo(uint uiAction, uint uiParam, out RECT pvParam, uint fWinIni);

    [DllImport("user32.dll")]
    public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);
    public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);

    [DllImport("user32.dll")]
    public static extern bool IsWindowVisible(IntPtr hWnd);

    [DllImport("user32.dll", CharSet = CharSet.Auto)]
    public static extern int GetWindowText(IntPtr hWnd, StringBuilder lpString, int nMaxCount);

    [DllImport("user32.dll")]
    public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);

    [DllImport("user32.dll")]
    public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);

    [DllImport("user32.dll")]
    public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);

    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool SetWindowPos(IntPtr hWnd, IntPtr hWndInsertAfter, int X, int Y, int cx, int cy, uint uFlags);

    [DllImport("user32.dll")]
    public static extern bool SetForegroundWindow(IntPtr hWnd);

    [StructLayout(LayoutKind.Sequential)]
    public struct RECT {
        public int Left;
        public int Top;
        public int Right;
        public int Bottom;
    }

    public const int SW_RESTORE = 9;
    public const uint SWP_NOZORDER = 0x0004;
    public const uint SWP_FRAMECHANGED = 0x0020;
    public const uint SWP_SHOWWINDOW = 0x0040;
    public const uint SPI_GETWORKAREA = 0x0030;

    public static RECT InitAndGetWorkArea() {
        try {
            SetProcessDpiAwarenessContext((IntPtr)(-4)); // DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2
        } catch {}
        RECT r = new RECT();
        SystemParametersInfo(SPI_GETWORKAREA, 0, out r, 0);
        return r;
    }

    public static int GetActualWidth(IntPtr hWnd) {
        if (hWnd != IntPtr.Zero) {
            RECT r;
            GetWindowRect(hWnd, out r);
            return (r.Right - r.Left);
        }
        return 0;
    }

    public static IntPtr FindBestWindow(string[] procNames, string[] titleKeywords, string[] excludeKeywords) {
        IntPtr bestHwnd = IntPtr.Zero;
        int maxArea = 0;

        EnumWindows((hWnd, lParam) => {
            if (IsWindowVisible(hWnd)) {
                RECT r;
                GetWindowRect(hWnd, out r);
                int w = r.Right - r.Left;
                int h = r.Bottom - r.Top;
                int area = w * h;

                if (w > 250 && h > 250) {
                    var sb = new StringBuilder(512);
                    GetWindowText(hWnd, sb, 512);
                    string title = sb.ToString();

                    uint pid = 0;
                    GetWindowThreadProcessId(hWnd, out pid);
                    string procName = "";
                    try {
                        procName = System.Diagnostics.Process.GetProcessById((int)pid).ProcessName;
                    } catch {}

                    bool excluded = false;
                    if (excludeKeywords != null) {
                        foreach (var ex in excludeKeywords) {
                            if (!string.IsNullOrEmpty(ex)) {
                                if (title.IndexOf(ex, StringComparison.OrdinalIgnoreCase) >= 0 ||
                                    procName.IndexOf(ex, StringComparison.OrdinalIgnoreCase) >= 0) {
                                    excluded = true;
                                    break;
                                }
                            }
                        }
                    }

                    if (!excluded) {
                        bool procMatched = false;
                        if (procNames != null) {
                            foreach (var p in procNames) {
                                if (!string.IsNullOrEmpty(p) && procName.Equals(p, StringComparison.OrdinalIgnoreCase)) {
                                    procMatched = true;
                                    break;
                                }
                            }
                        }

                        bool titleMatched = false;
                        if (titleKeywords != null) {
                            foreach (var t in titleKeywords) {
                                if (!string.IsNullOrEmpty(t) && title.IndexOf(t, StringComparison.OrdinalIgnoreCase) >= 0) {
                                    titleMatched = true;
                                    break;
                                }
                            }
                        }

                        if (procMatched || titleMatched) {
                            if (area > maxArea) {
                                maxArea = area;
                                bestHwnd = hWnd;
                            }
                        }
                    }
                }
            }
            return true;
        }, IntPtr.Zero);

        return bestHwnd;
    }

    public static void Snap(IntPtr hWnd, int x, int y, int w, int h) {
        if (hWnd != IntPtr.Zero) {
            ShowWindow(hWnd, SW_RESTORE);
            SetWindowPos(hWnd, IntPtr.Zero, x, y, w, h, SWP_NOZORDER | SWP_FRAMECHANGED | SWP_SHOWWINDOW);
        }
    }
}
"@
    Add-Type -TypeDefinition $csharpSource
}

$workArea = [StudioSnap]::InitAndGetWorkArea()
$totalW = $workArea.Right - $workArea.Left
$totalH = $workArea.Bottom - $workArea.Top
$startX = $workArea.Left
$startY = $workArea.Top

Write-Host "====================================================================" -ForegroundColor Cyan
Write-Host " Mahabharat Multi-Agent Studio - 3 Vertical Panels" -ForegroundColor Yellow
Write-Host " Mode: $Layout | Physical Monitor Resolution: ${totalW}x${totalH}" -ForegroundColor Green
Write-Host "====================================================================" -ForegroundColor Cyan

# 1. Detect Claude Window (Claude Desktop App or CLI)
$claudeHwnd = [StudioSnap]::FindBestWindow(
    @("claude"),
    @("Claude", "Welcome back"),
    $null
)
if ($claudeHwnd -eq [IntPtr]::Zero) {
    # Fallback to Terminal if user runs Claude Code in Windows Terminal
    $claudeHwnd = [StudioSnap]::FindBestWindow(
        @("WindowsTerminal"),
        @("Claude Code", "Terminal"),
        $null
    )
}

# 2. Detect Antigravity IDE (Gemini #1 - Creative Lead / Code)
$ideHwnd = [StudioSnap]::FindBestWindow(
    @("Antigravity IDE"),
    @("Antigravity IDE", "mahabharat"),
    $null
)

# 3. Detect Standalone Antigravity (Gemini #2 - QA / Production)
$app2Hwnd = [StudioSnap]::FindBestWindow(
    @("Antigravity"),
    @("Antigravity"),
    @("IDE")
)

# Report Window Detections
if ($claudeHwnd -ne [IntPtr]::Zero) {
    Write-Host " [OK] Found Claude Desktop" -ForegroundColor Green
} else {
    Write-Host " [!] Claude Desktop window not found. Please ensure Claude is open." -ForegroundColor Yellow
}

if ($ideHwnd -ne [IntPtr]::Zero) {
    Write-Host " [OK] Found Antigravity IDE" -ForegroundColor Green
} else {
    Write-Host " [!] Antigravity IDE window not found." -ForegroundColor Yellow
}

if ($app2Hwnd -ne [IntPtr]::Zero) {
    Write-Host " [OK] Found Standalone Antigravity" -ForegroundColor Green
} else {
    Write-Host " [!] Standalone Antigravity window not found." -ForegroundColor Yellow
}

# Apply Selected Layout
if ($Layout -eq "Columns3") {
    # -------------------------------------------------------------------------
    # DEFAULT: Three Vertical Columns Side-by-Side
    # 1. Snap Claude to Left (minimum possible width)
    # 2. Measure Claude's actual physical width (handles Electron min-width)
    # 3. Place Antigravity IDE and Standalone Antigravity seamlessly with NO overlap
    # -------------------------------------------------------------------------
    $targetClaudeW = [int]($totalW / 3)
    [StudioSnap]::Snap($claudeHwnd, $startX, $startY, $targetClaudeW, $totalH)

    # Allow Windows OS to apply clamp and read back actual width
    Start-Sleep -Milliseconds 150
    $actualClaudeW = [StudioSnap]::GetActualWidth($claudeHwnd)
    if ($actualClaudeW -le 100 -or $actualClaudeW -gt ($totalW - 400)) {
        $actualClaudeW = $targetClaudeW
    }

    # Remaining monitor space divided equally between Antigravity IDE and Standalone
    $remW = $totalW - $actualClaudeW
    $wIde = [int]($remW / 2)
    $wApp2 = $remW - $wIde

    $ideX = $startX + $actualClaudeW
    $app2X = $ideX + $wIde

    Write-Host "`nApplying Dynamic 3-Column Vertical Layout (Zero Overlap)..." -ForegroundColor Cyan
    Write-Host "  -> Left Panel   [$startX, $startY, $actualClaudeW, $totalH]           : Claude Desktop (min width: $actualClaudeW px)" -ForegroundColor White
    Write-Host "  -> Center Panel [$ideX, $startY, $wIde, $totalH]           : Antigravity IDE (width: $wIde px)" -ForegroundColor White
    Write-Host "  -> Right Panel  [$app2X, $startY, $wApp2, $totalH]          : Standalone Antigravity (width: $wApp2 px)" -ForegroundColor White

    [StudioSnap]::Snap($ideHwnd, $ideX, $startY, $wIde, $totalH)
    [StudioSnap]::Snap($app2Hwnd, $app2X, $startY, $wApp2, $totalH)

} elseif ($Layout -eq "SnapGrid") {
    # 3-Panel Snap Grid (IDE on Left, Claude and Antigravity stacked on Right)
    $wLeft = [int]($totalW / 2)
    $wRight = $totalW - $wLeft
    $hTop = [int]($totalH / 2)
    $hBottom = $totalH - $hTop

    Write-Host "`nApplying 3-Panel Grid Layout..." -ForegroundColor Cyan
    Write-Host "  -> Left Panel   [$startX, $startY, $wLeft, $totalH]        : Antigravity IDE" -ForegroundColor White
    Write-Host "  -> Top-Right    [$($startX+$wLeft), $startY, $wRight, $hTop]    : Claude Desktop" -ForegroundColor White
    Write-Host "  -> Bottom-Right [$($startX+$wLeft), $($startY+$hTop), $wRight, $hBottom]: Standalone Antigravity" -ForegroundColor White

    [StudioSnap]::Snap($ideHwnd, $startX, $startY, $wLeft, $totalH)
    [StudioSnap]::Snap($claudeHwnd, $startX + $wLeft, $startY, $wRight, $hTop)
    [StudioSnap]::Snap($app2Hwnd, $startX + $wLeft, $startY + $hTop, $wRight, $hBottom)

} elseif ($Layout -eq "ClaudeMainGrid") {
    # Claude on Left (Full Height), Antigravity Windows on Right
    $wLeft = [int]($totalW / 2)
    $wRight = $totalW - $wLeft
    $hTop = [int]($totalH / 2)
    $hBottom = $totalH - $hTop

    Write-Host "`nApplying Claude-Main Grid Layout..." -ForegroundColor Cyan
    Write-Host "  -> Left Panel   [$startX, $startY, $wLeft, $totalH]        : Claude Desktop" -ForegroundColor White
    Write-Host "  -> Top-Right    [$($startX+$wLeft), $startY, $wRight, $hTop]    : Antigravity IDE" -ForegroundColor White
    Write-Host "  -> Bottom-Right [$($startX+$wLeft), $($startY+$hTop), $wRight, $hBottom]: Standalone Antigravity" -ForegroundColor White

    [StudioSnap]::Snap($claudeHwnd, $startX, $startY, $wLeft, $totalH)
    [StudioSnap]::Snap($ideHwnd, $startX + $wLeft, $startY, $wRight, $hTop)
    [StudioSnap]::Snap($app2Hwnd, $startX + $wLeft, $startY + $hTop, $wRight, $hBottom)
}

Write-Host "`n[DONE] 3 Vertical Panels aligned seamlessly with zero overlap! Borders remain flexible." -ForegroundColor Green
Write-Host "Tip: You can rerun anytime simply by typing: .\snap_tri_panel.ps1" -ForegroundColor Gray
