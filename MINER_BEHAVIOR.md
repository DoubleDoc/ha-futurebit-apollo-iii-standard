# Apollo III Standard: measured performance and behavior

How one FutureBit Apollo III Standard actually behaves, measured through this integration: power modes, the tuner, start-up, and pool failover.

| | |
|---|---|
| Apollo software | **Web OS v2.1.3** (shown in the Apollo dashboard; the miner API does not report it) and the **Web OS v2.1.4 beta** |
| Controller OS | Ubuntu 26.04 (as reported by the integration's `Operating system` sensor) |
| Hardware | One Apollo III Standard from launch, which has the Full Node's controller (8-core ARM, 8 GB) and no Node SSD (see the README's [Tested unit](README.md#tested-unit)); one hashboard with 21 chips[^controller] |
| Wall power | A TP-Link KP125M smart plug[^plug] since 2026-12-08, in Super ECO so far. It measures the whole unit: hashboard, power-supply losses, controller and fan |

**Results can change with a new Web OS or miner release.** Each section says when it was measured.

## Key findings

1. **Every power mode reaches its hashrate target**, 26–36 minutes after a restart on v2.1.4 (23–34 on v2.1.3). Hashrate is stable after 3–5 minutes; power and efficiency only settle when the tuner reaches Holding.
2. **v2.1.4 beta against v2.1.3:** hashrate 0.2–1.0 % higher in every mode; Balanced and Turbo settle 85–95 mV lower, with about 2 % less power; Turbo's warm-up no longer pins the fan at 100 % and peaks at 344 W instead of 376 W.
3. **Wall power is about 45 % above the reported hashboard power** in Super ECO: 130.6 W against 89.8 W, so 16.08 J/TH at the wall against 11.05 J/TH on the dashboard.
4. **The reported hashboard power can switch between two levels** about 6–7 W apart for hours, while the wall reading stays flat. So far it followed a mode change and cleared after a power cycle (limited testing, Super ECO only).
5. **Pool failover works but does not fail back:** the miner moves to its backup pool within about 1 to 4.3 minutes and stays there until it is restarted or loses the backup.

## Performance by power mode

Steady state after Holding, **v2.1.4 beta (v2.1.3 in brackets)**. v2.1.4 measured 2026-12-06/08 over 60 minutes after Holding; v2.1.3 on 2026-11-27/28 over 30 minutes. ± is one standard deviation of the 15-second readings. Power is the miner's reported hashboard power.

| Mode | FutureBit target | Hashrate | Power | Efficiency | Board voltage | Avg chip temp | Fan PWM |
|---|---|---|---|---|---|---|---|
| Super ECO | 8 TH/s | 8.12 ± 0.04 TH/s (8.04) | 89.4 ± 3.6 W (82.7)[^superecopower] | 11.01 ± 0.44 J/TH (10.28) | 5.22 V (5.18) | 55.0 °C (55.5) | 14 % (13) |
| Eco | 12 TH/s | 12.27 ± 0.05 TH/s (12.21) | 161.2 ± 1.5 W (161.6) | 13.14 ± 0.13 J/TH (13.23) | 5.93 V (5.93) | 58.2 °C (59.0) | 28 % (24) |
| Balanced | 15 TH/s | 15.34 ± 0.05 TH/s (15.30) | 230.9 ± 1.7 W (235.8) | 15.06 ± 0.12 J/TH (15.41) | 6.315 V (6.40) | 65.0 °C (64.0) | 42 % (41) |
| Turbo | 18 TH/s | 18.40 ± 0.06 TH/s (18.36) | 309.5 ± 1.9 W (315.4) | 16.82 ± 0.11 J/TH (17.18) | 6.695 V (6.79) | 69.0 °C (68.0) | 80 % (84) |

### Timing after a miner restart

| Mode | First hashes | Hashrate stable | Start-up errors cleared (5 min) | Peak chip errors | Tuner settled (Holding), v2.1.4 (v2.1.3) |
|---|---|---|---|---|---|
| Super ECO | 50 s | 190 s | 370 s | 66.6 % | 36.1 min after a reboot, 33.8 min after a restart (24.7) |
| Eco | 40 s | 220 s | 400 s | 92.9 % | 32.6 min (25.5) |
| Balanced | 81 s | 241 s | 401 s | 65.9 % | 29.3 min (23.1) |
| Turbo | 40 s | 300 s | 420 s | 82.7 % | 26.4 min (33.5) |

The first four columns are miner uptime on v2.1.3 (2026-11-16). "Hashrate stable": every sample within 5 % of the steady hashrate and 30-second chip errors under 5 %. Every start has a burst of chip errors; the 30-second rate falls under 5 % within 171–280 s, the 5-minute rate only after 370–420 s, which is why the `high_error_rate` check waits out the start-up grace.

![Hashrate and power in the first minutes after a miner restart, for each power mode (2026-11-16 runs)](docs/power-modes.svg)

### Warm-up peaks and fan headroom

| Mode | Max chip temp (steady) | Peak chip temp | Peak power | Fan PWM max, steady / warm-up |
|---|---|---|---|---|
| Super ECO | 57 °C (57) | 61 °C after a reboot, 63 °C after Turbo (59) | 124 W after a reboot, 118 W after Turbo (103) | 14 % / 20 % (14 % / 15 %) |
| Eco | 66 °C (66) | 69 °C (69) | 187 W (184) | 28 % / 36 % (24 % / 32 %) |
| Balanced | 75 °C (74) | 84 °C (82) | 263 W (273) | 42 % / 49 % (41 % / 53 %) |
| Turbo | 80 °C (79) | 90 °C (90) | 344 W (376) | 80 % / 80 % (84 % / 100 %) |

Peaks are the highest readings from the start to the end of the window. On v2.1.3, Turbo pinned the fan at 100 % from 6.5 to about 17 minutes and settled at 84 %, leaving little cooling headroom; on v2.1.4 it rose steadily to 80 %. Super ECO to Balanced never exceed 53 %.

### v2.1.4 beta against v2.1.3

- **Hashrate** is 0.2–1.0 % higher in every mode.
- **Balanced and Turbo** settled 85–95 mV lower, with about 2 % less power and better efficiency.
- **Super ECO and Eco** differ by less than the drift seen within a single v2.1.3 run. Super ECO's v2.1.3 window fell in a switching run and reads low (see [Hashboard power reading variation](#hashboard-power-reading-variation)); against 24 hours of steady Super ECO on v2.1.3 just before the update (88.3 W, 10.95 J/TH) v2.1.4 differs by about 1 %.
- **Fan:** Turbo's steady fan 4 points lower with chips about 1 °C warmer; Eco's fan 4 points higher. The room was about 4 °F warmer for the v2.1.4 runs (70.9–71.6 °F against 66.6–67.5 °F), which may explain part of that.
- **Time to Holding:** Super ECO, Eco and Balanced 6–11 minutes longer, Turbo 7 minutes shorter. In the slower runs the voltage was within 0.03 V of final after 10–15 minutes, then made small corrections for another 9–11 minutes, each restarting Holding's 10-minute count.
- Each mode has one window per release (two for Super ECO on v2.1.4), so differences this small are not established as effects of the release.

What FutureBit's guide says about these numbers:

- **Power is board-level, not wall power.** The dashboard's Power usage is the hashboard's power; the power supply, controller and fan add to it, so a plug-in meter reads higher.
- **The power figures are approximate (±10 %)** and vary with room temperature, airflow and the individual unit.
- **The tuner is sensitive to its surroundings.**
- **Judge by the 1 hour average after tuning has finished.**

The differences between releases (about 2 % or less) are small next to the variation FutureBit describes with room, airflow and unit.

## Wall power and real efficiency

Super ECO on the v2.1.4 beta, the three steady runs (78.6 hours after Holding, Dec 8–12, 2026). Time-weighted means, ± one standard deviation of the 155 back-to-back 30-minute means.

| Mode | Hashboard power | Wall power | Difference | Hashrate | Efficiency, hashboard | Efficiency, wall |
|---|---|---|---|---|---|---|
| Super ECO | 89.75 ± 0.34 W | 130.57 ± 0.27 W | +40.8 W | 8.12 TH/s | 11.05 ± 0.04 J/TH | 16.08 ± 0.04 J/TH |
| Eco, Balanced, Turbo | | not measured (before the plug was fitted) | | | | |

- **The difference** is power-supply losses, the controller[^controller] and the fan; the plug can't separate them.
- **Efficiency:** hashboard efficiency is the miner's own figure (hashboard power over its 30-second hashrate); wall efficiency is wall power over the same hashrate.
- **The three runs agree:** wall 130.3–130.9 W, hashboard 89.5–90.0 W. 30-minute means ranged 88.7–90.7 W (hashboard) and 130.0–131.2 W (wall).
- **Single 15-second readings** (as the dashboard and Home Assistant show them) scatter more: hashboard ± 2.52 W and 0.31 J/TH, wall ± 1.05 W and 0.14 J/TH. The live hashboard number looks about 2.4 times as jumpy as the wall's.
- **The two switching runs** (17.7 hours) are left out; see the next section.

## Hashboard power reading variation

Super ECO only, one unit, 2026-11-27 to 2026-12-12, on v2.1.3 and the v2.1.4 beta. **Limited testing:** 11 runs of 1 to 90 hours, wall power on the last five, each kind of start tried one to four times. Treat it as an observation to confirm.

**What happens.** In some runs the reported hashboard power switches between two levels about 6–7 W apart (around 86 and 93 W, or 10.6 and 11.5 J/TH), staying at each for minutes to hours, while hashrate, board voltage, fan and chip temperature stay the same. In other runs it holds one level, with 30-minute means within about ±1 W.

**The wall does not follow.** In the two switching runs measured with the plug, 30-minute means of hashboard power ranged 83.9–94.2 W (± 2.82 W) while wall power stayed within 128.6–129.6 W (129.30 ± 0.19 W), and the two were unrelated (r = 0.03 and 0.13). In the steady runs they moved together (5-minute means, r = 0.62–0.80). In the Dec 7–8 run a coarser circuit meter showed the same: when the hashboard read 6.0 W higher, the circuit read 3.5 W lower. So the switching appears to be in the reported hashboard power, not in what the miner draws. The cause is not known.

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

This suggests that a mode change sets the reading switching, a restart in the same mode leaves it as it was, and a power cycle clears it.

![Share of time at each Super ECO efficiency after Holding: v2.1.4 beta over 31.7 hours (Dec 7–8, switching) against v2.1.3 over 86.7 hours (Dec 3–6, steady)](docs/super-eco-efficiency.svg)

- **Averages:** whole-run hashboard averages were 87.4–90.5 W in switching runs and 88.5–90.0 W in steady ones, but any 30-minute window in a switching run can be off by about ±5 W. Wall power was about 1 W lower in the switching runs (129.3–129.4 W against 130.3–130.9 W), with board voltage at 5.205–5.21 V against 5.225–5.235 V; whether that is linked is not known.
- **Not explained by room temperature:** run means were 65.9–68.8 °F in switching runs and 66.3–69.0 °F in steady ones; within long runs, power and room temperature were only weakly related (r between −0.48 and 0.23).
- **Readings stay correlated:** in a switching run neighbouring 15-second readings are strongly correlated (lag-1 r = 0.88) and efficiency is bimodal, so the 15-second ± understates how far a single window can sit from the long-run mean (up to about 14 % in the 23.5-hour v2.1.3 run).
- **Other modes:** not known. Their 60-minute windows show no switching, but they are short.
- **In practice:** to compare power or efficiency, use 30-minute means over several hours, or a wall meter. If hashboard power swings after a mode change, FutureBit's shutdown (power menu, System, Shutdown; wait for the front light to go off), then switching off and on again, restored steady readings both times here. FutureBit's guide advises against repeated power cycling, so this is a test result, not a routine.

## Pool failover and recovery

Measured on Web OS v2.1.3: configuration from FutureBit's `apolloapi-v2` source at the v2.1.3 tag, timing from two forced failovers on 2026-11-29 (Home Assistant polling every 15 s).

- **Two pools are used.** The first two enabled pools in the dashboard's pool settings become the primary and backup (`configurator.js`: `-host`/`-port`, `-host2`/`-port2`). Further pools are ignored, and the miner has no command to switch pools while it runs.
- **Failover time depends on how the primary fails:**
  - **Pool stopped** (connections refused): on the backup **within about a minute**, with no shares left unanswered.
  - **Traffic silently dropped** (as with a dead link): the miner kept sending shares into the dead connection for 2 minutes (17 shares, none answered), and was on the backup about **4.3 minutes** after its last accepted share.
- **It does not return to the primary by itself.** It stayed on the backup after the primary was back in both tests; after a one-minute outage on 2026-11-27 it stayed there 16.6 hours, until a miner restart. A restart always starts on the primary.
- **Losing the backup sends it back without a restart.** With the primary answering and the miner's traffic to the backup blocked, it was back on the primary **4.3 and 4.5 minutes** later. That works as an automatic recovery (block the backup until the miner returns, then remove the block); it needs a router or firewall change, so the integration doesn't do it, but `Backup pool active` is the trigger to use.
- **Nothing else changes.** Through all four switches the miner kept hashing at about 8.0 TH/s, did not restart and did not retune. The cost is the uncredited work while it moves: up to about 4.5 minutes when it times out, much less when the pool refuses connections.
- **Statistics are per pool.** Share counters start from 0 on the backup and carry on from the old totals when it returns; the miner's `reconnections` counter stayed 0. Since v1.1.1 the integration counts a switch away from the primary in `Miner error count` (`Switched to backup pool`), and `Backup pool active` compares the active pool with the saved pool list.

## Methodology and caveats

**Steady-state windows.** Each mode ran from a miner restart (the mode select, then the restart button, from Home Assistant) until `Tuning state` read Holding, then 30 minutes (v2.1.3) or 60 minutes (v2.1.4) more. Values are time-weighted means of 15-second polls (about 120 or 240 samples) with ± one standard deviation; board voltage and fan PWM come from the DVFS log. v2.1.4 is FutureBit's beta (API `7ca86c7`, UI `4620c77`). Super ECO on v2.1.4 was measured twice, after the update's reboot and straight after Turbo; the windows agreed within 0.2 % on hashrate, power and efficiency, so its steady values pool both. The v2.1.3 Super ECO run began with a miner restart not sent from Home Assistant (2026-11-27); the others were restarted from Home Assistant.

**Two kinds of "settled".** Hashrate is held at the target and settles in 3–5 minutes. The tuner keeps lowering the board voltage much longer, so power, efficiency, voltage, fan and temperature are only settled after Holding. A first version of these tables (2026-11-16) averaged about 3 minutes after start-up errors cleared, so its voltage, power and efficiency read 3–10 % high and its fan PWM 7–19 % high.

**Holding is not the end of tuning.** The DVFS log (every ~3 s) is the only source of the active hashrate target, board voltage setpoint, fan PWM and tuner phase. The phase label stays `TUNE_STEPPING_UP` (DVFS state `NORMAL`) in every mode, before and after settling, so it can't show whether tuning is done. `Tuning state` reports observed changes instead: Holding once the voltage setpoint and chip clock (`osc`) have not changed for 10 minutes, Adjusting for 10 minutes after any change (the raw label is its `tuner_phase` attribute). After Holding the tuner still trims the voltage in 5 mV steps, hours apart: Super ECO stepped 4 times in 23.5 hours on v2.1.3 (5.18 to 5.20 V) and 4 times in 31.7 hours on v2.1.4 (5.22 to 5.24 V). No voltage step occurred in any v2.1.4 table window. The chip clock never changed after the start. The fan has its own controller, which `Tuning state` ignores. One 30-second reading of 5.53 V in Super ECO, between two of 5.18 V, is unexplained.

**Variability within a window.** Hashrate varies 0.3–0.5 % (one standard deviation), power and efficiency 0.6–1.7 %; single readings reach further (for example Balanced power 232–259 W). All readings are kept. Efficiency in the v2.1.3 Super ECO and Turbo windows is consistent with a normal distribution (Jarque-Bera, p = 0.49 and 0.84); Eco and Balanced are not (p ≈ 0), because each has one reading far above the rest (Eco 14.52 J/TH at 174.2 W, Balanced 17.21 J/TH at 259.0 W, each with a dip in hashrate), one poll before that window's only voltage step. The 23.5-hour Super ECO data does not confirm a link between voltage steps and power jumps.

**Caveats.**
- One unit, with a non-standard controller[^controller]; other units may differ.
- One steady window per mode and release (two for Super ECO on v2.1.4); the Super ECO hashboard figures can move ±5 W in a switching run.
- Room temperature, from a thermostat about 1 m (3 ft) from the miner: 70.9–71.6 °F (21.6–22.0 °C) in the v2.1.4 windows, 66.6–67.5 °F (19.2–19.7 °C) in the v2.1.3 windows, about 66.8 °F (19.3 °C) for the start-up runs.
- Wall power is measured in Super ECO only, with a plug of unspecified accuracy[^plug].

**More steady-state readings** (same windows, v2.1.4 (v2.1.3)):

| Mode | Chip speed | Hashes per clock | Board temp | Chip voltage (mean) | Hit rate | Fan | Chip errors (5 min) | Chip clock |
|---|---|---|---|---|---|---|---|---|
| Super ECO | 387 GH/s (383) | 945 (936) | 54.0 °C (54.2) | 0.241 V (0.245) | 0.993 (0.980) | 1,611 rpm (1,483) | 0.72 % (1.07) | 409 MHz |
| Eco | 584 GH/s (582) | 952 (947) | 56.0 °C (57.0) | 0.270 V (0.270) | 1.000 (0.999) | 2,539 rpm (2,311) | 0.05 % (0.07) | 614 MHz |
| Balanced | 730 GH/s (729) | 952 (950) | 62.3 °C (62.0) | 0.284 V (0.288) | 1.000 (1.000) | 3,393 rpm (3,335) | 0.00 % (0.02) | 767 MHz |
| Turbo | 876 GH/s (874) | 951 (949) | 65.0 °C (63.0) | 0.298 V (0.302) | 1.000 (0.999) | 5,336 rpm (5,557) | 0.00 % (0.00) | 921 MHz |

[^controller]: **Controller card.** 8-core ARM (4× Cortex-A76, 4× Cortex-A55), 8 GB, no Node SSD: the Full Node's controller. The system identifies the unit as `Apollo 3`, so Web OS v2.1.4's Standard-only miner start-up option is not used. The controller's power is included in the wall readings.

[^plug]: **Smart plug.** TP-Link KP125M on Matter, a reading about every 10 s at 0.001 W resolution. TP-Link does not specify its measurement accuracy ([KP125M specifications](https://www.kasasmart.com/us/products/smart-plugs/kasa-smart-plug-slim-energy-monitoring-kp125m)).

[^superecopower]: Wider than in the steady long runs (15-second ± 2.52 W; 30-minute means 89.75 ± 0.34 W). The two 1-hour windows (± 3.2 and 4.0 W) are too short to tell whether the reading was switching (see [Hashboard power reading variation](#hashboard-power-reading-variation)).
