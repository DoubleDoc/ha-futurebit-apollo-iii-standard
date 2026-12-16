# Apollo III Standard: measured performance and behavior

How one FutureBit Apollo III Standard actually behaves, measured through this integration: power modes, the tuner, start-up, and pool failover.

## Software and hardware measured

| | |
|---|---|
| Apollo software | Web OS v2.1.3 and v2.1.4 beta |
| Hardware | Apollo III Standard, launch unit with the Full Node controller[^controller] |
| Wall power | TP-Link KP125M smart plug[^plug], Super ECO only |

**Results can change with a new Web OS or miner release.**  Each section below says when it was measured.

## Key findings

- **Hashrate is stable in 5 minutes; power settles in 23–46.**
- **v2.1.4 uses about 2 % less power in Balanced and Turbo.**
- **The wall draws 40.7 W more than the hashboard in super-eco mode:** 16.06 J/TH, not 11.04.
- **Hashboard power can switch between two levels after a mode change;** the wall doesn't.
- **The miner on the backup pool does not automatically return to the primary pool without a backup pool failure.**

## Performance by power mode

v2.1.4 beta, Dec 6–15, 2026 (v2.1.3, Nov 27 – Dec 6), after tuning settles. ± one standard deviation of 5-minute means.

| Mode | Hashrate | Power | Efficiency | Board voltage | Avg chip temp | Fan PWM |
|---|---|---|---|---|---|---|
| Super ECO[^superecopower] | 8.12 ± 0.01 TH/s (8.07) | 89.6 ± 0.8 W (88.7) | 11.04 ± 0.10 J/TH (11.00) | 5.22 V (5.21) | 54.9 °C (54.8) | 14 % (14) |
| Eco | 12.27 ± 0.01 TH/s (12.21) | 161.2 ± 0.3 W (161.6) | 13.14 ± 0.03 J/TH (13.23) | 5.93 V (5.93) | 58.2 °C (59.0) | 28 % (24) |
| Balanced | 15.34 ± 0.02 TH/s (15.30) | 230.9 ± 0.6 W (235.8) | 15.06 ± 0.04 J/TH (15.41) | 6.315 V (6.40) | 65.0 °C (64.0) | 42 % (41) |
| Turbo | 18.40 ± 0.02 TH/s (18.36) | 309.5 ± 0.6 W (315.4) | 16.82 ± 0.03 J/TH (17.18) | 6.695 V (6.79) | 69.0 °C (68.0) | 80 % (84) |

| Mode | Hashrate stable (v2.1.3, Nov 16) | Tuning settled | Peak power | Peak chip temp | Warm-up fan max |
|---|---|---|---|---|---|
| Super ECO | 3.2 min | 34–46 min (25) | 117–124 W (103) | 60–63 °C (59) | 20 % (15) |
| Eco | 3.7 min | 33 min (26) | 187 W (184) | 69 °C (69) | 36 % (32) |
| Balanced | 4.0 min | 29 min (23) | 263 W (273) | 84 °C (82) | 49 % (53) |
| Turbo | 5.0 min | 26 min (34) | 344 W (376) | 90 °C (90) | 80 % (100) |

![Hashrate and power in the first minutes after a miner restart, for each power mode (2026-11-16 runs)](docs/power-modes.svg)

- **v2.1.4:** hashrate 0.2–0.6 % higher; Balanced and Turbo run 85–95 mV lower; Turbo's fan no longer hits 100 %.

What the Futurebit Guide says about these numbers:

- **Power is board-level, not wall power.** The dashboard's Power usage is the hashboard's power; the power supply, controller and fan add to it, so a plug-in meter reads higher.
- **The power figures are approximate (±10 %)** and vary with room temperature, airflow and the individual unit.
- **The tuner is sensitive to its surroundings.**
- **Judge by the 1 hour average after tuning has finished**

## Wall power and real efficiency

Super ECO, v2.1.4 beta, Dec 8–15, 2026, 147.1 hours. ± one standard deviation of 5-minute means.

| Mode | Hashboard power | Wall power | Difference | Hashrate | Efficiency, hashboard | Efficiency, wall |
|---|---|---|---|---|---|---|
| Super ECO | 89.56 ± 0.85 W | 130.30 ± 0.78 W | +40.7 W | 8.12 TH/s | 11.04 ± 0.10 J/TH | 16.06 ± 0.09 J/TH |
| Eco, Balanced, Turbo | | not measured (before the plug was fitted) | | | | |


## Hashboard power reading variation

Super ECO only, Nov 27 – Dec 15, 2026. **Limited testing.**

- **Reported power switches between about 86 and 93 W for hours;** wall power, hashrate and voltage don't change.
- **A mode change starts it; a power cycle clears it.**

| Run | Web OS | Started by | Hours | Hashboard, 30-min means | Wall, 30-min means | Reading |
|---|---|---|---|---|---|---|
| Nov 27–28 | v2.1.3 | Restart (cause unknown) | 23.5 | 82.6–94.3 W | – | switching |
| Nov 29 – Dec 2 | v2.1.3 | Mode changes | 67.8 | 81.4–94.5 W | – | switching |
| Dec 2 | v2.1.3 | Power outage | 7.7 | 88.1–88.9 W | – | steady |
| Dec 2–6 | v2.1.3 | Power cut | 89.7 | 87.4–90.1 W | – | steady |
| Dec 6 | v2.1.4 | Reboot | 1.0 | 89.3–89.5 W | – | steady |
| Dec 7–8 | v2.1.4 | Mode changes | 42.8 | 84.2–94.8 W | did not follow | switching |
| Dec 8–9 | v2.1.4 | Power cycle | 25.4 | 89.3–90.7 W | 130.7–131.2 W | steady |
| Dec 9–10 | v2.1.4 | Mode change | 12.2 | 83.9–94.2 W | 128.6–129.6 W | switching |
| Dec 10–11 | v2.1.4 | Power cycle | 34.2 | 88.9–90.5 W | 130.0–130.9 W | steady |
| Dec 11–12 | v2.1.4 | Restart, same mode | 19.0 | 88.7–90.1 W | 130.0–130.7 W | steady |
| Dec 12–13 | v2.1.4 | Mode change | 6.8 | 84.1–91.9 W | 129.1–129.6 W | switching |
| Dec 13–15 | v2.1.4 | Power cycle | 68.5+ | 88.2–90.9 W | 129.5–130.4 W | steady |

![Share of time at each Super ECO efficiency after Holding, v2.1.4 beta: steady runs measured at the wall (147.1 hours, Dec 8–15) against all switching runs (61.7 hours, Dec 7–13)](docs/super-eco-efficiency.svg)

The histogram pools the v2.1.4 steady runs measured at the wall (147.1 hours) and all v2.1.4 switching runs (61.7 hours).

## Pool failover and recovery

Web OS v2.1.3, Nov 29, 2026.

- **Only the first two pools are used.**
- **Fails over in about 1 minute** (pool down) **or 4.3 minutes** (traffic dropped).
- **Does not automatically return to the primary pool without a backup pool failure.** Blocking the backup returns it in about 4.5 minutes.

## Methodology and caveats

- **One unit.**
- **Averages:** time-weighted means of 15-second readings after tuning settles. Eco, Balanced and Turbo: one window of 60 minutes (v2.1.4) or 30 minutes (v2.1.3). Super ECO: whole steady runs.
- **± values:** one standard deviation of 5-minute means.
- **Run ranges:** lowest and highest 30-minute means.
- **Tuning settled:** voltage and chip clock unchanged for 10 minutes (`Tuning state` Holding).
- **Room:** about 4 °F warmer for the v2.1.4 Eco, Balanced and Turbo runs.

[^controller]: 8-core ARM, 8 GB, no Node SSD. Its power is included in the wall readings.

[^plug]: TP-Link does not specify its measurement accuracy ([KP125M specifications](https://www.kasasmart.com/us/products/smart-plugs/kasa-smart-plug-slim-energy-monitoring-kp125m)).

[^superecopower]: Super ECO uses only steady runs: 147.1 hours on v2.1.4 (four runs, Dec 8–15) and 89.7 hours on v2.1.3 (Dec 2–6), not a single 60- or 30-minute window. See [Hashboard power reading variation](#hashboard-power-reading-variation).
