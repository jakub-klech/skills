---
name: pc-log-analysis
description: "Analyze HWiNFO (CSV), CoreCycler and Windows Event Log data when diagnosing stability, overclocking and crashes on a Windows PC. Use for any question about a crash, freeze, boost clock, temperatures or a stability test result."
metadata:
  version: 2.0.0
---

# PC log analysis

## Before you start

- Establish the paths: HWiNFO log folder, CoreCycler folder, report folder. Save them in the project instructions or `CLAUDE.md` so you do not ask twice.
- Read the project notes if there are any: current BIOS and driver profile, earlier failures of the same kind, theories already disproved. Otherwise you will repeat a diagnosis that was already rejected.
- If you have no access to the logs, **say plainly what cannot be checked.** Do not guess file contents.

## Main rule

Keep **measured** apart from **inferred**. Every claim has a source: a specific log line, a CSV row or an Event Log entry. If something cannot be checked, say that it is an inference.

Never declare stability after one run.

## Environment pitfalls, avoid them from the start

- Python on Windows is **`py`**, not `python3` (`python3` may hit the Microsoft Store stub)
- The **`$` character may be stripped** from commands on the way to the shell, so variables, `$_` and `$PSItem` do not survive. Use `Select-Object -ExpandProperty`, or save the script to a file and run it with `powershell -NoProfile -ExecutionPolicy Bypass -File`
- The console may use a legacy code page and fail on non-ASCII characters. **Write results to a file and read the file** instead of printing to the console
- `reg query` may be blocked. Replacement: `Get-ItemProperty 'HKLM:\...'`
- `foreach(...)` as an expression does not work in PowerShell 5.1
- `[double]::TryParse` returns 0 for a decimal point under some locales. In Python replace the comma with a point, in PowerShell use `-as [double]`
- A broad `Get-Process | Format-Table` can print a hundred thousand characters. Narrow it with `-Name` and `ConvertTo-Csv -NoTypeInformation`

**A pattern that works:** write a `.py` or `.ps1` script to the project folder, run it, save the result to a file, read the file.

## HWiNFO CSV, parsing mechanics

Column names, separators and encoding depend on the Windows locale and HWiNFO language. This section was worked out on a Polish system (cp1250, decimal comma, about **429 columns**). The names below are English equivalents, so confirm them against the header of the actual file. Check the first 3 bytes before decoding (EF BB BF means UTF-8 with BOM).
Interval: 2000 ms for short tests, 5000 ms for overnight ones.

- **Column indexes shift after every restart** (HWiNFO renumbers sensors). **Map by header name, never by a fixed index**
- **Anchor matching on ASCII fragments** (`Global`, `Effective Clock`, `PPT Limit`, `Presented`, `Frame Time`, `Tctl`), because accented characters get damaged on the way
- **the date may have no leading zeros**: `3.11.2026`, not `03.11.2026`
- **the time may have no leading zeros**: `10:9:0.199`, not `10:09:00.199`. `strptime('%H:%M:%S')` fails on that, so split and parse by hand
- **decimal comma** under some locales: replace it with a point before `float()`
- the last rows of the file are a **footer**: filter by row length and by whether the date field starts with a digit
- `(avg)` columns may be empty, use the raw column

### Diagnostic signatures

| what to check | threshold and meaning |
|---|---|
| `Frequency Limit - Global [MHz]` | do not assume the expected value from memory or from this table: take it from the current profile (PBO/CO and limit setting) or an earlier log of the same profile. The reading is dynamic and depends on load: compare it with the profile value at the same load and check whether the board lowered the limit. Confirm PBO/CO state with the `CPU VDDCR_VDD Voltage` against the profile baseline |
| a gap > 5 s between samples | **a system freeze or a driver reset**, even if it recovered |
| `Core N T0 Effective Clock` vs `Core N Clock` | **a ratio < 97% means clock stretching** |
| `Core N Clock (perf #X)` | the parentheses reveal the **core ranking according to AMD** |
| the GPU PPT limit column | compare with the value set in the driver: a drop to the factory value means **the driver lost the profile** |
| GPU core voltage (VDDCR_GFX) | real voltage under load. The slider in Adrenalin (AMD) is a **ceiling of the V/f curve**, not a set voltage |
| `GPU D3D Usage [%]` | **an average above 90% means you are measuring the graphics card, not the CPU** |
| Infinity Fabric clock (FCLK), memory controller clock (UCLK) | should be flat at the values of the current profile; do not assume the number from memory |
| SPD Hub, memory chip temperature | check the sensor event threshold and the operating range of the chips in SPD: **the event threshold (often 55 C) is not a safety limit** |
| last row of the file | **the moment of the freeze, to the second** |

When looking for the moment of failure, always look at the **loaded core**, not the first one you see. A core that is not under test shows idle, and it is easy to conclude wrongly that the whole machine was idle.

**A gap above 5 s in the HWiNFO log is the most reliable diagnostic tool for GPU driver resets.** It shows them to the second even when Windows recorded nothing.

## CoreCycler

Logs are in the `logs\` subfolder of the CoreCycler directory.

- Proof that Curve Optimizer is really applied: the line **`Curve Optimizer values successfuly set`** (the typo is in the tool) plus a list of offsets for all cores. If the line is missing, PBO is off in the BIOS and the whole run tests factory settings
- **`suspendPeriodically` must be 0.** The `Threads` method hangs y-cruncher: threads come back as "ok", load stays at zero, a `CPULOAD` error follows and the script itself hangs
- **120 s is time per test, not per core.** With three tests that is over 6 minutes per core
- State after a freeze: the `.automode` file (timestamp, tested core, CO values). **The timestamp is computed from local time, not UTC.** Do not convert it as UTC
- **CO values disappear after a restart.** Any measurement without a restart after the test measures an undocumented configuration
- Exit only with CTRL+C, otherwise the scheduled task `\CoreCycler\CoreCycler AutoMode Startup Task` stays behind

**Clean single-core y-cruncher does not prove CO stability.** On one machine (Ryzen X3D) more than 2 h of tests at a CO of about -40 gave zero computation errors and still a hard freeze: the test does not touch the **transition from idle to full boost.**

## Event Log, classifying the crash

This distinction decides what you blame. Check, do not guess.

| symptom | trace | culprit |
|---|---|---|
| system freeze | `6008` + `Kernel-Power 41`, no minidump | CPU, RAM, power |
| BSOD | `6008` + `41` + a file in `C:\Windows\Minidump` | driver or CPU/RAM |
| GPU driver crash | `Display 4101` (TDR) | GPU, driver |
| game crash | `Application Error 1000` with the exe name | game, driver, less often CPU |
| **no POST** | **zero entries**, Windows never started | look elsewhere |
| **freeze in BIOS** | nothing, sometimes `6008` from a manual reset | **do not confuse with instability** |
| nothing in the logs | no entries | unresolved |

**No `6008` means the system survived. That rules out a freeze, but not a CPU computation error**, which can take down a single application.

**Do not count every `6008` as a failure.** A manual reset with the case button leaves the same trace. Ask.

**`User32 1074` + `Winlogon 7002` before the start is an ordinary shutdown or restart (Start menu, Windows Update), not a failure.**

Queries that work:

```powershell
Get-WinEvent -FilterHashtable @{LogName='System'; Id=6008,41}
Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='Microsoft-Windows-WHEA-Logger'}
Get-WinEvent -FilterHashtable @{LogName='Application'; Id=1000,1001}
Get-ChildItem 'C:\Windows\Minidump'
```

Note: `Id=13,14` in the System log are ordinary shutdown and start markers (Kernel-General, Wininit), **not a TDR**. Do not mix them up when filtering.

## Boot failures, a separate class

**A failed POST leaves no trace in the Event Log.** Do not look for these failures in system logs.

**EZ Debug LEDs that are off do not indicate a freeze.** On MSI boards the LED lights up at the stage where POST stopped and goes out when that stage passes. A hang on memory leaves **DRAM lit permanently**. All four dark means "POST has not started yet".

**Boot time is a free indicator.** On DDR5, a few seconds to POST means the board used saved memory training (Memory Context Restore). A minute or two means full training from scratch.

## Correlate before you form a theory

For every crash put three things together:

1. **The time from the Event Log** to the second
2. **The last HWiNFO rows** from that window
3. **What was set at the time**, read from the log, not from the file name or memory

File names lie: a log labeled "Boost +200" may have been recorded with +200 off. **Always verify the state with a sensor, not a label.**

**If two variables moved together, the result is confounded and proves nothing.** Mark it as confounded and propose an experiment that separates them instead of naming a culprit.

**A caveat about sample size is not decoration.** If you write that one sample is not enough, the result stays confounded, not "almost certain".

A crash, a TM5 error or a WHEA event while tuning RAM: undo the last step. Two failures in a row: go back to the last stable profile and only then plan further.

## Benchmark repeatability

At least three runs. **Compute the detection threshold from the baseline spread before the change.** A change below the threshold is noise, not a result.

## After the analysis

Save in the project notes: what happened and when (to the second), the settings, the conclusion with its status (proven, confounded, open, disproved), the next step. A correction is a new entry, not an edit of the old one.

Every claim has a marker: `[MEASURED]`, `[INFERRED]` or `[UNCERTAIN]`. The raw log stays on disk and the notes hold its path.
