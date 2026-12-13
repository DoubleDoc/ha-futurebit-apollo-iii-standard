# Apollo III Standard: measured performance and behavior

How one FutureBit Apollo III Standard actually behaves, measured through this integration: power modes, the tuner, start-up, and pool failover.

## Software and hardware measured

| | |
|---|---|
| Apollo software | **Web OS v2.1.3** (shown in the Apollo dashboard; the miner API does not report it). Power modes were also measured on the **Web OS v2.1.4 beta** |
| Controller OS | Ubuntu 26.04 (as reported by the integration's `Operating system` sensor) |
| Hardware | One Apollo III Standard from launch, which has the Full Node's controller (8-core ARM, 8 GB) and no Node SSD (see the README's [Tested unit](README.md#tested-unit)); one hashboard with 21 chips[^controller] |
| Wall power | A TP-Link KP125M smart plug[^plug] since 2026-12-08, in Super ECO so far. It measures the whole unit: hashboard, power-supply losses, controller and fan |

**Results can change with a new Web OS or miner release.**  Each section below says when it was measured.

## Key findings

- **Every mode reaches its hashrate target.** Hashrate is stable within 5 minutes of a restart; power and efficiency settle 23–36 minutes later.
- **v2.1.4 beta uses about 2 % less power in Balanced and Turbo** than v2.1.3, at 0.2–1.0 % more hashrate.
- **The wall draws 40.8 W more than the reported hashboard power** in Super ECO: 16.08 J/TH at the wall against 11.05 J/TH.
- **Reported hashboard power can switch between two levels 6–7 W apart** while the wall stays flat. Seen after mode changes; cleared by a power cycle.
- **Pool failover takes 1–4.3 minutes, and the miner does not fail back by itself.**

## Performance by power mode

Steady state after Holding, v2.1.4 beta (2026-12-06/08) with v2.1.3 (2026-11-27/28) in brackets. ± is one standard deviation of the 15-second readings.

| Mode | FutureBit target | Hashrate | Power | Efficiency | Board voltage | Avg chip temp | Fan PWM |
|---|---|---|---|---|---|---|---|
| Super ECO | 8 TH/s | 8.12 ± 0.04 TH/s (8.04) | 89.4 ± 3.6 W (82.7)[^superecopower] | 11.01 ± 0.44 J/TH (10.28) | 5.22 V (5.18) | 55.0 °C (55.5) | 14 % (13) |
| Eco | 12 TH/s | 12.27 ± 0.05 TH/s (12.21) | 161.2 ± 1.5 W (161.6) | 13.14 ± 0.13 J/TH (13.23) | 5.93 V (5.93) | 58.2 °C (59.0) | 28 % (24) |
| Balanced | 15 TH/s | 15.34 ± 0.05 TH/s (15.30) | 230.9 ± 1.7 W (235.8) | 15.06 ± 0.12 J/TH (15.41) | 6.315 V (6.40) | 65.0 °C (64.0) | 42 % (41) |
| Turbo | 18 TH/s | 18.40 ± 0.06 TH/s (18.36) | 309.5 ± 1.9 W (315.4) | 16.82 ± 0.11 J/TH (17.18) | 6.695 V (6.79) | 69.0 °C (68.0) | 80 % (84) |

What the Futurebit Guide says about these numbers:

- **Power is board-level, not wall power.** The dashboard's Power usage is the hashboard's power; the power supply, controller and fan add to it, so a plug-in meter reads higher.
- **The power figures are approximate (±10 %)** and vary with room temperature, airflow and the individual unit.
- **The tuner is sensitive to its surroundings.**
- **Judge by the 1 hour average after tuning has finished**

The differences between Web OS versions measured below (about 2 % or less) are small next to the variation FutureBit describes with room, airflow and unit.

### Timing after a restart

| Mode | First hashes | Hashrate stable | Start-up errors cleared | Peak chip errors | Tuner settled (Holding) |
|---|---|---|---|---|---|
| Super ECO | 50 s | 190 s | 370 s | 66.6 % | 36.1 min after a reboot, 33.8 min after a restart (24.7) |
| Eco | 40 s | 220 s | 400 s | 92.9 % | 32.6 min (25.5) |
| Balanced | 81 s | 241 s | 401 s | 65.9 % | 29.3 min (23.1) |
| Turbo | 40 s | 300 s | 420 s | 82.7 % | 26.4 min (33.5) |

First four columns: v2.1.3, 2026-11-16.

![Hashrate and power in the first minutes after a miner restart, for each power mode (2026-11-16 runs)](docs/power-modes.svg)

### Peaks and fan headroom

| Mode | Max chip temp (steady) | Peak chip temp | Peak power | Fan PWM max, steady / warm-up |
|---|---|---|---|---|
| Super ECO | 57 °C (57) | 61 °C after a reboot, 63 °C after Turbo (59) | 124 W after a reboot, 118 W after Turbo (103) | 14 % / 20 % (14 % / 15 %) |
| Eco | 66 °C (66) | 69 °C (69) | 187 W (184) | 28 % / 36 % (24 % / 32 %) |
| Balanced | 75 °C (74) | 84 °C (82) | 263 W (273) | 42 % / 49 % (41 % / 53 %) |
| Turbo | 80 °C (79) | 90 °C (90) | 344 W (376) | 80 % / 80 % (84 % / 100 %) |

### v2.1.4 beta against v2.1.3

- **Hashrate is 0.2–1.0 % higher** in every mode.
- **Balanced and Turbo settle 85–95 mV lower**, with about 2 % less power.
- **Super ECO and Eco are within run-to-run drift.**
- **Turbo's warm-up fan stops at 80 %** instead of 100 %, and peak power falls from 376 to 344 W.
- **Holding takes 26–36 minutes**, against 23–34.
- **One window per mode**, so these differences are not established as effects of the release.

## Wall power and real efficiency

Super ECO, v2.1.4 beta, three steady runs (78.6 hours, Dec 8–12). ± is one standard deviation of the 30-minute means.

| Mode | Hashboard power | Wall power | Difference | Hashrate | Efficiency, hashboard | Efficiency, wall |
|---|---|---|---|---|---|---|
| Super ECO | 89.75 ± 0.34 W | 130.57 ± 0.27 W | +40.8 W | 8.12 TH/s | 11.05 ± 0.04 J/TH | 16.08 ± 0.04 J/TH |
| Eco, Balanced, Turbo | | not measured (before the plug was fitted) | | | | |

- **The difference is power-supply losses, the controller and the fan.** The plug can't separate them.
- **Wall efficiency** is wall power over the miner's 30-second hashrate.
- **Single 15-second readings scatter more:** hashboard ± 2.52 W, wall ± 1.05 W.

## Hashboard power reading variation

Super ECO only, one unit, Nov 27 – Dec 12. **Limited testing.**

- **Reported hashboard power can switch between two levels**, about 86 and 93 W, for minutes to hours. Hashrate, voltage, fan and chip temperature don't change.
- **The wall does not follow.** Hashboard 30-minute means 83.9–94.2 W, wall 128.6–129.6 W (r = 0.03 and 0.13).
- **It appears to be in the reported value, not in what the miner draws.** The cause is not known.

| Run (local time) | Web OS | What came before | Hours after Holding | Hashboard, 30-minute means | Wall, 30-minute means | Hashboard reading |
|---|---|---|---|---|---|---|
| Nov 27–28 | v2.1.3 | A miner restart not sent from Home Assistant (cause not recorded) | 23.5 | 82.6–94.3 W | – | switching |
| Nov 29 – Dec 2 | v2.1.3 | Mode changes (the power-mode tests, ending Turbo → Super ECO), no power cut | 67.8 | 81.4–94.5 W | – | switching |
| Dec 2 | v2.1.3 | Power outage | 7.7 | 88.1–88.9 W | – | steady |
| Dec 2–6 | v2.1.3 | Power cut (UPS test) | 89.7 | 87.4–90.1 W | – | steady |
| Dec 6 | v2.1.4 | Reboot at the end of the Web OS update, from a steady run | 1.0 | 89.3–89.5 W | – | steady (short) |
| Dec 7–8 | v2.1.4 | Mode changes (the power-mode tests), no power cut | 42.8 | 84.2–94.8 W | circuit meter: did not follow | switching |
| Dec 8–9 | v2.1.4 | Shutdown and power cycle (plug fitted) | 25.4 | 89.3–90.7 W | 130.7–131.2 W | steady |
| Dec 9–10 | v2.1.4 | Turbo for 5 minutes, then Super ECO; no power cut | 12.2 | 83.9–94.2 W | 128.6–129.6 W | switching |
| Dec 10–11 | v2.1.4 | Shutdown and power cycle | 34.2 | 88.9–90.5 W | 130.0–130.9 W | steady |
| Dec 11–12 | v2.1.4 | Super ECO restart: no mode change, no power cut | 19.0 | 88.7–90.1 W | 130.0–130.7 W | steady |
| Dec 12 | v2.1.4 | Eco for 5 minutes, then Super ECO; no power cut | 5.5 (to 11:17 PM) | 84.1–91.9 W | 129.1–129.6 W | switching |

| What came before | Runs | Hashboard reading |
|---|---|---|
| A power cut, or a shutdown and power cycle | 4 | all steady |
| A restart or reboot in the same mode, from a steady run | 2 | both steady (one only 1 hour) |
| A mode change without a power cut | 4 | all switching |

![Share of time at each Super ECO efficiency after Holding: v2.1.4 beta over 31.7 hours (Dec 7–8, switching) against v2.1.3 over 86.7 hours (Dec 3–6, steady)](docs/super-eco-efficiency.svg)

- **A mode change starts it; a power cycle clears it.** A restart in the same mode leaves it as it was.
- **Room temperature does not explain it.**
- **Compare power over several hours of 30-minute means, or with a wall meter.**
- **A shutdown and power cycle restored steady readings both times.** FutureBit advises against repeated power cycling.

## Pool failover and recovery

Web OS v2.1.3, two forced failovers on 2026-11-29.

- **Only the first two enabled pools are used**, as primary and backup.
- **Failover takes about 1 minute** if the pool refuses connections, **about 4.3 minutes** if its traffic is silently dropped.
- **The miner does not fail back by itself.** It stays on the backup until restarted (16.6 hours once).
- **Blocking the backup sends it back to the primary** in 4.3–4.5 minutes, without a restart. `Backup pool active` can trigger this.
- **Hashing continues through a switch**, with no restart or retune. Up to 4.5 minutes of work goes uncredited.
- **Share counters are per pool**, and the miner's `reconnections` stays 0. The integration counts switches in `Miner error count`.

## Methodology and caveats

- **Windows:** a restart, then Holding, then 30 minutes (v2.1.3) or 60 minutes (v2.1.4); time-weighted means of 15-second polls.
- **Holding:** board voltage and chip clock unchanged for 10 minutes. The tuner still trims voltage in 5 mV steps hours later.
- **Super ECO on v2.1.4** pools two windows, after a reboot and after Turbo; they agreed within 0.2 %.
- **Within a window,** hashrate varies ± 0.3–0.5 %, power and efficiency ± 0.6–1.7 %. All readings are kept.
- **Room temperature:** 70.9–71.6 °F for v2.1.4, 66.6–67.5 °F for v2.1.3.
- **One unit, one window per mode,** with a non-standard controller.

More steady-state readings, v2.1.4 beta (v2.1.3):

| Mode | Chip clock | Chip speed | Hashes per clock | Board temp | Chip voltage (mean) | Hit rate | Fan | Chip errors (5 min) |
|---|---|---|---|---|---|---|---|---|
| Super ECO | 409 MHz | 387 GH/s (383) | 945 (936) | 54.0 °C (54.2) | 0.241 V (0.245) | 0.993 (0.980) | 1,611 rpm (1,483) | 0.72 % (1.07) |
| Eco | 614 MHz | 584 GH/s (582) | 952 (947) | 56.0 °C (57.0) | 0.270 V (0.270) | 1.000 (0.999) | 2,539 rpm (2,311) | 0.05 % (0.07) |
| Balanced | 767 MHz | 730 GH/s (729) | 952 (950) | 62.3 °C (62.0) | 0.284 V (0.288) | 1.000 (1.000) | 3,393 rpm (3,335) | 0.00 % (0.02) |
| Turbo | 921 MHz | 876 GH/s (874) | 951 (949) | 65.0 °C (63.0) | 0.298 V (0.302) | 1.000 (0.999) | 5,336 rpm (5,557) | 0.00 % (0.00) |

[^controller]: **Controller card.** 8-core ARM (4× Cortex-A76, 4× Cortex-A55), 8 GB, no Node SSD: the Full Node's controller. The system identifies the unit as `Apollo 3`, so Web OS v2.1.4's Standard-only miner start-up option is not used. The controller's power is included in the wall readings.

[^plug]: **Smart plug.** TP-Link KP125M on Matter, a reading about every 10 s at 0.001 W resolution. TP-Link does not specify its measurement accuracy ([KP125M specifications](https://www.kasasmart.com/us/products/smart-plugs/kasa-smart-plug-slim-energy-monitoring-kp125m)).

[^superecopower]: Steady long runs: 89.75 ± 0.34 W (30-minute means). See [Hashboard power reading variation](#hashboard-power-reading-variation).
