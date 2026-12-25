---
name: cyberpunk-benchmark
description: "Cyberpunk 2077 as a measuring instrument for PC tuning: run protocol, reading summary.json, detection threshold, pairwise comparison, ceilings (VSync, limiter), run validation. Use when comparing CPU, RAM or GPU settings with the game's built-in benchmark."
metadata:
  version: 2.0.0
---

# Cyberpunk 2077 as a measuring instrument

The built-in benchmark always moves the camera along the same path and saves the result to a file, which makes it good for comparisons. The numbers below come from one machine (Ryzen X3D, Radeon RX 7900 XTX, 3440x1440, November 2026). Treat them as an order of magnitude and measure your own spread.

Conclusions do not automatically carry over to other games. Late-game strategy titles depend on a single thread and memory latency, ray-traced games on the GPU.

## Presets and roles

| preset | measures | spread (std dev) | threshold at n=3 |
|---|---|---|---|
| 1280x720, low textures, RT, upscaling and FG off, high crowd density | CPU and memory | about 0.5% | about 1.2% |
| native resolution, Ultra without upscaling | GPU | about 0.15% | about 0.5% |

VSync and the FPS limit are off in the game and in the driver. At 720p the test took 64.25 to 64.27 s in every run: if the time is off, the settings changed.

**Compute the detection threshold from the spread of the baseline before you measure the other side.** A difference below the threshold is noise.

## Where to take the result from

The game saves every run in `Documents\CD Projekt Red\Cyberpunk 2077\benchmarkResults\benchmark_<date>_<time>\`: `summary.json` and `frames.csv`.

`summary.json` (UTF-8 with BOM, keys under `Data`): `averageFps`, `minFps`, `maxFps`, `time`, `renderWidth`, `renderHeight`, `windowMode`, `verticalSync`, `fpsClamp`, `upscalingType`, `frameGenerationType`, `presetName`. Codes observed: `windowMode` 2 is fullscreen, 1 is borderless; `fpsClamp` -1 means no limit.

Do not compute the result from a HWiNFO log: the second half of the test is much slower than the first, so the result depends on how much of the log falls outside the test (spread up to 18%). The log is there to confirm conditions.

## Protocol

1. Before measuring, write down what you are changing (one variable), the log folder and the threshold.
2. Check VSync and the FPS limiter in the driver, globally and in the game profile. Restart the game after every driver change.
3. 720p: discard the first run after starting the game (it came out about 4% too high). GPU-limited presets did not show this jump.
4. Four runs in one game session, without going back to the desktop.
5. Read the results and settings from `summary.json`.
6. The other side of the comparison: the same number of runs, a session of similar length, the same window mode.

## Comparing two series

- A series drops as the machine warms up (at 720p about 1.4 to 2.2% from run 1 to run 4). Compare pairwise by position: first with first, second with second. The same sign in every pair says more than the average alone.
- The baseline must be identical except for one variable, including settings you assume are constant (PBO, window mode, driver).
- Frame generation: the result is displayed frames, not rendered ones. Do not compare it with a series without FG, not even in 1% lows.

## Pitfalls

- **A ceiling instead of a result.** A spread of 0.00% does not prove precision. On a 175 Hz panel five runs gave exactly 174.90 FPS, because the driver forced VSync although it was off in the game. A round value (170.00) is usually a limiter in the game profile.
- **A lost GPU profile.** The driver can silently return to factory settings. Check the power limit in the log.
- **PBO and Curve Optimizer.** Core voltage and clock against the baseline show whether they are active, not the profile name.
- **Background.** Close overlays, animated wallpapers and the browser. HWiNFO with frequent polling has a cost too: use it on both sides of the comparison or not at all.

## Validate the series before drawing conclusions

Reject a series, and say so, when:
- the run time differs from the others,
- FPS sits at the panel refresh rate or a limiter,
- `windowMode`, `verticalSync`, `fpsClamp`, resolution, upscaling or FG differ between the sides,
- the GPU power limit, memory clocks or PBO state differ from the plan,
- the sides have a different number of runs, or the first 720p run was not discarded.

## After measuring

Save every run, including rejected ones with the reason: result, settings, conditions from the log, log path. Mark claims `[MEASURED]`, `[INFERRED]` or `[UNCERTAIN]`. For reading HWiNFO logs, use the `pc-log-analysis` skill if it is installed.
