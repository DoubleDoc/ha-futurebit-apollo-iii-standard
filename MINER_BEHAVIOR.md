# Apollo III Standard: measured performance and behavior

How one FutureBit Apollo III Standard actually behaves, measured through this integration: power modes, the tuner, start-up, and pool failover.

## Software and hardware measured

| | |
|---|---|
| Apollo software | **Web OS v2.1.3** (shown in the Apollo dashboard; the miner API does not report it). Power modes were also measured on the **Web OS v2.1.4 beta** |
| Hardware | One Apollo III Standard from launch, which has the Full Node's controller (8-core ARM, 8 GB) and no Node SSD (see the README's [Tested unit](README.md#tested-unit)); one hashboard with 21 chips[^controller] |
| Wall power | A TP-Link KP125M smart plug[^plug] since 2026-12-08, in Super ECO so far. It measures the whole unit: hashboard, power-supply losses, controller and fan |

**Results can change with a new Web OS or miner release.**  Each section below says when it was measured.

## Key findings

- **Hashrate is stable within 5 minutes of a restart;** power and efficiency only after 23–36 minutes.
- **v2.1.4 beta uses about 2 % less power in Balanced and Turbo** than v2.1.3, at 0.2–1.0 % more hashrate.
- **The wall draws 40.8 W more than the reported hashboard power** in Super ECO: 16.08 J/TH at the wall against 11.05 J/TH.
- **Reported hashboard power can switch between two levels 6–7 W apart** while the wall stays flat. Seen after mode changes; cleared by a power cycle.
- **Pool failover takes 1–4.3 minutes, and the miner does not fail back by itself.**

## Performance by power mode

Steady state after Holding, v2.1.4 beta (2026-12-06/08) with v2.1.3 (2026-11-27/28) in brackets. ± is one standard deviation of the 15-second readings.

| Mode | Hashrate | Power | Efficiency | Board voltage | Avg chip temp | Fan PWM |
|---|---|---|---|---|---|---|
| Super ECO | 8.12 ± 0.04 TH/s (8.04) | 89.4 ± 3.6 W (82.7)[^superecopower] | 11.01 ± 0.44 J/TH (10.28) | 5.22 V (5.18) | 55.0 °C (55.5) | 14 % (13) |
| Eco | 12.27 ± 0.05 TH/s (12.21) | 161.2 ± 1.5 W (161.6) | 13.14 ± 0.13 J/TH (13.23) | 5.93 V (5.93) | 58.2 °C (59.0) | 28 % (24) |
| Balanced | 15.34 ± 0.05 TH/s (15.30) | 230.9 ± 1.7 W (235.8) | 15.06 ± 0.12 J/TH (15.41) | 6.315 V (6.40) | 65.0 °C (64.0) | 42 % (41) |
| Turbo | 18.40 ± 0.06 TH/s (18.36) | 309.5 ± 1.9 W (315.4) | 16.82 ± 0.11 J/TH (17.18) | 6.695 V (6.79) | 69.0 °C (68.0) | 80 % (84) |

What the Futurebit Guide says about these numbers:

- **Power is board-level, not wall power.** The dashboard's Power usage is the hashboard's power; the power supply, controller and fan add to it, so a plug-in meter reads higher.
- **The power figures are approximate (±10 %)** and vary with room temperature, airflow and the individual unit.
- **The tuner is sensitive to its surroundings.**
- **Judge by the 1 hour average after tuning has finished**

The differences between Web OS versions measured below (about 2 % or less) are small next to the variation FutureBit describes with room, airflow and unit.

### Timing after a restart

| Mode | First hashes | Hashrate stable | Start-up errors cleared | Tuner settled (Holding) |
|---|---|---|---|---|
| Super ECO | 50 s | 190 s | 370 s | 33.8–36.1 min (24.7) |
| Eco | 40 s | 220 s | 400 s | 32.6 min (25.5) |
| Balanced | 81 s | 241 s | 401 s | 29.3 min (23.1) |
| Turbo | 40 s | 300 s | 420 s | 26.4 min (33.5) |

First three columns: v2.1.3 only.

![Hashrate and power in the first minutes after a miner restart, for each power mode (2026-11-16 runs)](docs/power-modes.svg)

### Warm-up peaks

| Mode | Peak chip temp | Peak power | Fan PWM max |
|---|---|---|---|
| Super ECO | 61–63 °C (59) | 118–124 W (103) | 20 % (15) |
| Eco | 69 °C (69) | 187 W (184) | 36 % (32) |
| Balanced | 84 °C (82) | 263 W (273) | 49 % (53) |
| Turbo | 90 °C (90) | 344 W (376) | 80 % (100) |

### v2.1.4 beta against v2.1.3

- **Hashrate is 0.2–1.0 % higher** in every mode.
- **Balanced and Turbo settle 85–95 mV lower**, with about 2 % less power.
- **Super ECO and Eco are within run-to-run drift.**
- **Turbo's warm-up fan stops at 80 %** instead of 100 %, and peak power falls from 376 to 344 W.
- **Holding takes 26–36 minutes**, against 23–34.
- **One window per mode and release**, so these differences are not established as effects of the release.

## Wall power and real efficiency

Super ECO, v2.1.4 beta, three steady runs (78.6 hours, Dec 8–12). ± is one standard deviation of the 30-minute means.

| Mode | Hashboard power | Wall power | Difference | Hashrate | Efficiency, hashboard | Efficiency, wall |
|---|---|---|---|---|---|---|
| Super ECO | 89.75 ± 0.34 W | 130.57 ± 0.27 W | +40.8 W | 8.12 TH/s | 11.05 ± 0.04 J/TH | 16.08 ± 0.04 J/TH |
| Eco, Balanced, Turbo | | not measured (before the plug was fitted) | | | | |

- **The difference is power-supply losses, the controller and the fan.** The plug can't separate them.
- **Wall efficiency** is wall power over the miner's hashrate.

## Hashboard power reading variation

Super ECO only, one unit, Nov 27 – Dec 12. **Limited testing.**

- **Reported hashboard power can switch between two levels**, about 86 and 93 W, for minutes to hours. Hashrate, voltage, fan and chip temperature don't change.
- **The wall does not follow.** Hashboard 30-minute means 83.9–94.2 W, wall 128.6–129.6 W (r = 0.03 and 0.13).
- **It appears to be in the reported value, not in what the miner draws.** The cause is not known.

| Run (local time) | Web OS | What came before | Hours after Holding | Hashboard, 30-minute means | Wall, 30-minute means | Hashboard reading |
|---|---|---|---|---|---|---|
| Nov 27–28 | v2.1.3 | Restart (cause not recorded) | 23.5 | 82.6–94.3 W | – | switching |
| Nov 29 – Dec 2 | v2.1.3 | Mode changes | 67.8 | 81.4–94.5 W | – | switching |
| Dec 2 | v2.1.3 | Power outage | 7.7 | 88.1–88.9 W | – | steady |
| Dec 2–6 | v2.1.3 | Power cut | 89.7 | 87.4–90.1 W | – | steady |
| Dec 6 | v2.1.4 | Reboot (Web OS update) | 1.0 | 89.3–89.5 W | – | steady (short) |
| Dec 7–8 | v2.1.4 | Mode changes | 42.8 | 84.2–94.8 W | circuit meter: did not follow | switching |
| Dec 8–9 | v2.1.4 | Shutdown and power cycle | 25.4 | 89.3–90.7 W | 130.7–131.2 W | steady |
| Dec 9–10 | v2.1.4 | Turbo for 5 minutes | 12.2 | 83.9–94.2 W | 128.6–129.6 W | switching |
| Dec 10–11 | v2.1.4 | Shutdown and power cycle | 34.2 | 88.9–90.5 W | 130.0–130.9 W | steady |
| Dec 11–12 | v2.1.4 | Restart, same mode | 19.0 | 88.7–90.1 W | 130.0–130.7 W | steady |
| Dec 12 | v2.1.4 | Eco for 5 minutes | 5.5 (still running) | 84.1–91.9 W | 129.1–129.6 W | switching |

| What came before | Runs | Hashboard reading |
|---|---|---|
| A power cut, or a shutdown and power cycle | 4 | all steady |
| A restart in the same mode | 2 | both steady (one only 1 hour) |
| A mode change without a power cut | 4 | all switching |

![Share of time at each Super ECO efficiency after Holding: v2.1.4 beta over 31.7 hours (Dec 7–8, switching) against v2.1.3 over 86.7 hours (Dec 3–6, steady)](docs/super-eco-efficiency.svg)

- **A mode change starts it; a power cycle clears it.** A restart in the same mode leaves it as it was. FutureBit advises against repeated power cycling.
- **Room temperature does not explain it.**
- **Compare power over several hours of 30-minute means, or with a wall meter.**

## Pool failover and recovery

Web OS v2.1.3, two forced failovers on 2026-11-29.

- **Only the first two enabled pools are used**, as primary and backup.
- **Failover takes about 1 minute** if the pool refuses connections, **about 4.3 minutes** if its traffic is silently dropped.
- **The miner does not fail back by itself.** It stays on the backup until restarted (16.6 hours once).
- **Blocking the backup sends it back to the primary** in 4.3–4.5 minutes, without a restart. `Backup pool active` can trigger this.
- **Hashing continues through a switch**, with no restart or retune. Up to 4.5 minutes of work goes uncredited.

## Methodology and caveats

- **Windows:** a restart, then Holding, then 30 minutes (v2.1.3) or 60 minutes (v2.1.4); time-weighted means of 15-second polls.
- **Holding:** board voltage and chip clock unchanged for 10 minutes. The tuner still trims voltage in 5 mV steps hours later.
- **Super ECO on v2.1.4** pools two windows, after a reboot and after Turbo; they agreed within 0.2 %.
- **Room temperature:** 70.9–71.6 °F for v2.1.4, 66.6–67.5 °F for v2.1.3.
- **One unit**, with a non-standard controller.
- **Wall power in Super ECO only.**

[^controller]: **Controller card.** The Full Node's controller (8-core ARM, 8 GB), no Node SSD. The unit identifies as `Apollo 3`, so v2.1.4's Standard-only start-up option is not used. Its power is included in the wall readings.

[^plug]: **Smart plug.** TP-Link does not specify its measurement accuracy ([KP125M specifications](https://www.kasasmart.com/us/products/smart-plugs/kasa-smart-plug-slim-energy-monitoring-kp125m)).

[^superecopower]: Steady long runs: 89.75 ± 0.34 W (30-minute means). See [Hashboard power reading variation](#hashboard-power-reading-variation).
