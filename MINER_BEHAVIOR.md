# Apollo III Standard: measured performance and behavior

How one FutureBit Apollo III Standard actually behaves, measured through this integration: power modes, the tuner, start-up, and pool failover. These are observations of one unit, not FutureBit specifications; FutureBit's own figures, and how this unit compares, are in the first section. This integration is unofficial and not endorsed by FutureBit (see the [README](README.md)).

## Software and hardware measured

| | |
|---|---|
| Apollo software | **Web OS v2.1.3** (shown in the Apollo dashboard; the miner API does not report it). Power modes were also measured on the **Web OS v2.1.4 beta** |
| Controller OS | Ubuntu 26.04 (as reported by the integration's `Operating system` sensor) |
| Hardware | One Apollo III Standard from launch, which has the Full Node's controller (8-core ARM, 8 GB) and no Node SSD (see the README's [Tested unit](README.md#tested-unit)); one hashboard with 21 chips[^controller] |
| Wall power | A TP-Link KP125M smart plug[^plug] since 2026-12-08, in Super ECO so far. It measures the whole unit: hashboard, power-supply losses, controller and fan |

**Results can change with a new Web OS or miner release.** The tuner, power modes and pool handling are all in FutureBit's software, so a future release may give different numbers or behavior. Each section below says when it was measured.

## Power modes: targets and results

Target hashrates from FutureBit's *Apollo III Product Guide*, Revision C (October 2026), for Apollo OS 2.1 (2.1.3 or later), with this unit's v2.1.4 beta results (below) alongside.

| Mode | FutureBit: target hashrate | This unit: hashrate | This unit: power | This unit: average chip temp |
|---|---|---|---|---|
| Super ECO | 8 TH/s | 8.12 TH/s | 89.4 W | 55.0 °C |
| Eco (default) | 12 TH/s | 12.27 TH/s | 161.2 W | 58.2 °C |
| Balanced | 15 TH/s | 15.34 TH/s | 230.9 W | 65.0 °C |
| Turbo | 18 TH/s | 18.40 TH/s | 309.5 W | 69.0 °C |

What the guide says about these numbers:

- **Power is board-level, not wall power.** The dashboard's Power usage is the hashboard's power; the power supply, controller and fan add to it, so a plug-in meter reads higher. This integration reports the same hashboard power.
- **The power figures are approximate (±10 %)** and vary with room temperature, airflow and the individual unit.
- **The tuner is sensitive to its surroundings.** The guide says the miner tunes its own voltage to reach the mode's hashrate target, over a range from roughly 50–60 W to about 400 W, and that a warmer room, a blocked intake or a different fan setting can change its efficiency, heat and stability.
- **Judge by the 1 hour average after tuning has finished**, and change one thing at a time. Watts per TH/s (W/TH) is the same number as J/TH here.

The differences between Web OS versions measured below (about 2 % or less) are small next to the variation FutureBit describes with room, airflow and unit, so they describe this unit rather than every Apollo III.

### Wall power

| Mode | Hashboard power | Wall power | Difference | Hashrate | Efficiency, hashboard | Efficiency, wall |
|---|---|---|---|---|---|---|
| Super ECO | 89.75 ± 0.34 W | 130.57 ± 0.27 W | +40.8 W (+45 %) | 8.12 TH/s | 11.05 ± 0.04 J/TH | 16.08 ± 0.04 J/TH |
| Eco, Balanced, Turbo | | not measured (before the plug was fitted) | | | | |

Super ECO on the v2.1.4 beta, from the three steady runs only (78.6 hours after Holding, Dec 8–12, room 64.6–68.7 °F; see [Power reading variation](#power-reading-variation)): time-weighted means, with ± one standard deviation of the 155 back-to-back 30-minute means (hashboard 88.7–90.7 W, wall 130.0–131.2 W). Hashboard efficiency is the miner's own figure (hashboard power over its 30-second hashrate); wall efficiency is wall power over the same hashrate. Single 15-second readings, as the dashboard and Home Assistant show them, scatter more: hashboard ± 2.52 W and 0.31 J/TH, wall ± 1.05 W and 0.14 J/TH, so the live hashboard number looks about 2.4 times as jumpy as the wall's. The power-mode tables below give ± for 15-second readings, so compare them with these. The three runs agree with each other: wall 130.3–130.9 W, hashboard 89.5–90.0 W.

The two switching runs (17.7 hours) are left out. In them the hashboard's 30-minute means spread ± 2.82 W (83.9–94.2 W) while the wall's stayed at 129.30 ± 0.19 W. The Super ECO row of the v2.1.4 power-mode table (89.4 ± 3.6 W) pools two 1-hour windows (± 3.2 and 4.0 W each), wider than the steady runs' 15-second ± 2.52 W; 1 hour is too short to tell whether either was switching.

The difference between wall and hashboard is power-supply losses, the controller[^controller] and the fan; the plug can't separate them. Eco, Balanced and Turbo were measured before the plug was fitted, so they have no wall figures.

## Measured power modes

### Web OS v2.1.4 beta (2026-12-06/08)

Measured on the same unit after updating to FutureBit's v2.1.4 beta (API `7ca86c7`, UI `4620c77`), with the same method as v2.1.3 below but a **60-minute** window: each preset ran from a miner restart until `Tuning state` read Holding, then 60 more minutes. Steady state is the time-weighted mean of that window, sampled every 15 s (about 240 samples), with ± one standard deviation. Modes were changed and the miner restarted from Home Assistant (the mode select, then the restart button). Super ECO was measured twice: once from the full reboot at the end of the Web OS update, and once from a restart straight after Turbo. The two windows agreed within 0.2 % on hashrate, power and efficiency, and exactly on board voltage, chip temperatures and fan PWM, so Super ECO's steady values pool both (120 minutes); its time to Holding and peaks are listed per start. The v2.1.3 values are in brackets. Room temperature was 70.9–71.6 °F (21.6–22.0 °C) across the five windows.

| Mode | Chip clock | Hashrate | Power | Efficiency | Max chip temp | Board voltage | Fan PWM | Fan PWM max (steady / warm-up) | Tuner settled (Holding) | Peak temp | Peak power |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Super ECO | 409 MHz | 8.12 ± 0.04 TH/s (8.04) | 89.4 ± 3.6 W (82.7) | 11.01 ± 0.44 J/TH (10.28) | 57 °C (57) | 5.22 V (5.18) | 14 % (13) | 14 % / 20 % (14 % / 15 %) | 36.1 min after the reboot, 33.8 min after a restart (24.7) | 61 °C / 63 °C (59) | 124 W / 118 W (103) |
| Eco | 614 MHz | 12.27 ± 0.05 TH/s (12.21) | 161.2 ± 1.5 W (161.6) | 13.14 ± 0.13 J/TH (13.23) | 66 °C (66) | 5.93 V (5.93) | 28 % (24) | 28 % / 36 % (24 % / 32 %) | 32.6 min (25.5) | 69 °C (69) | 187 W (184) |
| Balanced | 767 MHz | 15.34 ± 0.05 TH/s (15.30) | 230.9 ± 1.7 W (235.8) | 15.06 ± 0.12 J/TH (15.41) | 75 °C (74) | 6.315 V (6.40) | 42 % (41) | 42 % / 49 % (41 % / 53 %) | 29.3 min (23.1) | 84 °C (82) | 263 W (273) |
| Turbo | 921 MHz | 18.40 ± 0.06 TH/s (18.36) | 309.5 ± 1.9 W (315.4) | 16.82 ± 0.11 J/TH (17.18) | 80 °C (79) | 6.695 V (6.79) | 80 % (84) | 80 % / 80 % (84 % / 100 %) | 26.4 min (33.5) | 90 °C (90) | 344 W (376) |

More steady-state readings (same windows):

| Mode | Chip speed | Hashes per clock | Avg chip temp | Board temp | Chip voltage (mean) | Hit rate | Fan | Chip errors (5 min) |
|---|---|---|---|---|---|---|---|---|
| Super ECO | 387 GH/s (383) | 945 (936) | 55.0 °C (55.5) | 54.0 °C (54.2) | 0.241 V (0.245) | 0.993 (0.980) | 1,611 rpm (1,483) | 0.72 % (1.07) |
| Eco | 584 GH/s (582) | 952 (947) | 58.2 °C (59.0) | 56.0 °C (57.0) | 0.270 V (0.270) | 1.000 (0.999) | 2,539 rpm (2,311) | 0.05 % (0.07) |
| Balanced | 730 GH/s (729) | 952 (950) | 65.0 °C (64.0) | 62.3 °C (62.0) | 0.284 V (0.288) | 1.000 (1.000) | 3,393 rpm (3,335) | 0.00 % (0.02) |
| Turbo | 876 GH/s (874) | 951 (949) | 69.0 °C (68.0) | 65.0 °C (63.0) | 0.298 V (0.302) | 1.000 (0.999) | 5,336 rpm (5,557) | 0.00 % (0.00) |

- **Compared with v2.1.3.** Hashrate is 0.2–1.0 % higher in every mode. In Balanced and Turbo the tuner settled 85–95 mV lower, with about 2 % less power and better efficiency. Super ECO and Eco are within the drift measured on v2.1.3 (see Variability below): Super ECO's v2.1.3 table window was unusually low, and against the 24 hours of Super ECO on v2.1.3 just before the update (88.3 W, 10.95 J/TH, time-weighted) it differs by about 1 %. Each mode has one window per version (two for Super ECO on v2.1.4), and the differences are smaller than that drift, so they are not established as an effect of the release.
- **Fan.** In Turbo the warm-up fan rose steadily to 80 % and never pinned at 100 % as it did on v2.1.3; peak power was lower (344 W against 376 W) and the peak chip temperature the same (90 °C). In steady Turbo the fan ran 4 points lower and the chips about 1 °C warmer. In Eco the fan ran 4 points higher. The room was about 4 °F (2.4 °C) warmer for the v2.1.4 runs: 70.9–71.6 °F (21.6–22.0 °C), against 66.6–67.5 °F (19.2–19.7 °C) in the hours of the v2.1.3 runs. That may account for part of Eco's higher fan and Turbo's warmer chips, but Turbo's fan ran lower despite the warmer room.
- **Time to Holding** was 26–36 minutes. Super ECO, Eco and Balanced took 6–11 minutes longer than on v2.1.3, Turbo 7 minutes less. In the slower runs the board voltage came within 0.03 V of its final value after 10–15 minutes, then kept making small corrections (up to 0.08 V from the final value) for another 9–11 minutes; each one restarts Holding's 10-minute count (see [Tuner behavior](#tuner-behavior)).
- No voltage step occurred in any v2.1.4 window, and `Tuning state` read Holding throughout.
- **Peaks** are the highest readings from the start to the end of the window. Super ECO's second start came straight after Turbo with the chips still warm, so its peaks (63 °C, 118 W) are not a cold start; the first (61 °C, 124 W) followed a full reboot.
- **Long Super ECO run.** Over 31.7 hours after Holding (Dec 7–8, measured as in Variability below), hashrate held at 8.11 TH/s (30-minute means within ±0.2 %) while power and efficiency shifted between two levels for minutes to hours at a time (about 86.7 W / 10.60 J/TH and 92.7 W / 11.46 J/TH; 30-minute means 84.3–94.8 W), and the tuner raised the board voltage four times in 5 mV steps (5.22 to 5.24 V). The 86.7 hours of Super ECO on v2.1.3 just before the update stayed at one level (30-minute means 87.4–89.9 W), so v2.1.3 has shown both patterns and the two levels are not established as a change in this release. This run followed the mode changes of the power-mode tests; for later tests with a wall meter, see [Power reading variation](#power-reading-variation). Room temperature over the v2.1.4 run was 64.8–70.9 °F (18.2–21.6 °C), and over the v2.1.3 run 65.8–72.0 °F (18.8–22.2 °C). 30-minute means of power and room temperature were only weakly related, with opposite signs (r = 0.23 on v2.1.4, −0.48 on v2.1.3), so room temperature does not explain the two levels.

![Share of time at each Super ECO efficiency after Holding: v2.1.4 beta over 31.7 hours (Dec 7–8) against v2.1.3 over 86.7 hours (Dec 3–6)](docs/super-eco-efficiency.svg)

### Web OS v2.1.3 (2026-11-27/28)

Measured on one Apollo III Standard (21 chips, Web OS v2.1.3), re-measured on 2026-11-27/28, at a room temperature of 66.6–67.5 °F (19.2–19.7 °C). Each preset ran from a miner restart until `Tuning state` read Holding, then 30 more minutes. Steady state is the time-weighted mean of that 30-minute window, sampled every 15 s (about 120 samples), with ± one standard deviation. Board voltage and fan PWM come from the DVFS log.

| Mode | Chip clock | Hashrate | Power | Efficiency | Max chip temp | Board voltage | Fan PWM | Fan PWM max (steady / warm-up) | Tuner settled (Holding) | Peak temp | Peak power |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Super ECO | 409 MHz | 8.04 ± 0.04 TH/s | 82.7 ± 1.4 W | 10.28 ± 0.17 J/TH | 57 °C | 5.18 V | 13 % | 14 % / 15 % | 24.7 min | 59 °C | 103 W |
| Eco | 614 MHz | 12.21 ± 0.05 TH/s | 161.6 ± 1.9 W | 13.23 ± 0.19 J/TH | 66 °C | 5.93 V | 24 % | 24 % / 32 % | 25.5 min | 69 °C | 184 W |
| Balanced | 767 MHz | 15.30 ± 0.05 TH/s | 235.8 ± 2.7 W | 15.41 ± 0.20 J/TH | 74 °C | 6.40 V | 41 % | 41 % / 53 % | 23.1 min | 82 °C | 273 W |
| Turbo | 921 MHz | 18.36 ± 0.05 TH/s | 315.4 ± 1.9 W | 17.18 ± 0.11 J/TH | 79 °C | 6.79 V | 84 % | 84 % / 100 % | 33.5 min | 90 °C | 376 W |

More steady-state readings (same windows):

| Mode | Chip speed | Hashes per clock | Avg chip temp | Board temp | Chip voltage (mean) | Hit rate | Fan | Chip errors (5 min) |
|---|---|---|---|---|---|---|---|---|
| Super ECO | 383 GH/s | 936 | 55.5 °C | 54.2 °C | 0.245 V | 0.980 | 1,483 rpm | 1.07 % |
| Eco | 582 GH/s | 947 | 59.0 °C | 57.0 °C | 0.270 V | 0.999 | 2,311 rpm | 0.07 % |
| Balanced | 729 GH/s | 950 | 64.0 °C | 62.0 °C | 0.288 V | 1.000 | 3,335 rpm | 0.02 % |
| Turbo | 874 GH/s | 949 | 68.0 °C | 63.0 °C | 0.302 V | 0.999 | 5,557 rpm | 0.00 % |

Start-up, as miner uptime (measured 2026-11-16, fault monitor of integration v1.0.7, room about 66.8 °F / 19.3 °C):

| Mode | First hashes | Chip errors under 5 % (30 s) | Hashrate stable | Start-up errors cleared (5 min) | Peak chip errors | Fault raised |
|---|---|---|---|---|---|---|
| Super ECO | 50 s | 190 s | 190 s | 370 s | 66.6 % | no |
| Eco | 40 s | 210 s | 220 s | 400 s | 92.9 % | no |
| Balanced | 81 s | 171 s | 241 s | 401 s | 65.9 % | no |
| Turbo | 40 s | 280 s | 300 s | 420 s | 82.7 % | no |

- **Two kinds of "settled".** Hashrate is held at the preset's target and settles in 3–5 minutes ("Hashrate stable": every sample within 5 % of the steady hashrate, 30-second chip errors under 5 %). The tuner keeps lowering the board voltage for much longer: Holding came after 23–34 minutes. Power, efficiency, voltage, fan PWM and temperature are only settled after Holding. The first version of this table (2026-11-16) averaged about 3 minutes after the start-up errors cleared, so its voltage, power and efficiency were 3–10 % too high and its fan PWM 7–19 % too high.
- **Variability.** Within each 30-minute window, hashrate varies by 0.3–0.5 % (one standard deviation) and power and efficiency by 0.6–1.7 %; single readings reach further (for example Balanced power 232–259 W). Over longer periods power moves more. In 23.5 hours of Super ECO after Holding, split into 46 back-to-back 30-minute windows measured the same way as the table, the window means of power ranged 82.6–94.3 W and of efficiency 10.26–11.71 J/TH, while hashrate stayed within 8.035–8.062 TH/s and chip temperature and fan PWM were steady. The cause is not known; later tests with a wall meter are in [Power reading variation](#power-reading-variation). That is about −7 % to +6 % around the 23.5-hour means (88.8 W, 11.04 J/TH), a band about 13–14 % wide. Each mode above has only one 30-minute window, which can sit anywhere in such a band, so at other times its power and efficiency can differ from the value shown by up to about 14 %. Super ECO's table window (10.28 J/TH) was the second lowest of the 46. The room cooled overnight in that run (63.7–67.5 °F, 17.6–19.7 °C), and power did not follow it (r = −0.06).
- **Distribution.** All readings are kept in the tables. Tested at the 15 s poll interval (Jarque-Bera): efficiency in the Super ECO and Turbo windows is consistent with a normal distribution (p = 0.49 and 0.84). Eco and Balanced are not (p ≈ 0): each window has one reading far above the rest (Eco 14.52 J/TH at 174.2 W, Balanced 17.21 J/TH at 259.0 W, each with a dip in hashrate), and that single reading accounts for much of its standard deviation. Both came one poll before the window's only logged voltage step, but the 23.5-hour Super ECO data does not confirm a link (its voltage steps came with power changes of −1.5 to +8 W, and 22 of 23 one-poll power jumps over 8 W had no voltage step within 60 s), so the cause is not established. Over 23.5 hours, Super ECO efficiency is not normal either: it has two levels, around 10.65 and 11.45 J/TH, matching the hours-long power shifts, and neighbouring readings are strongly correlated (lag-1 r = 0.88).
- **Fan headroom.** "Fan PWM max" is the highest reading in the steady window and during warm-up (from one minute after the start, because the fan reports a start-up duty first). Super ECO to Balanced never exceed 53 %. Turbo pins the fan at 100 % during warm-up (from 6.5 to about 17 minutes) and settles at 84 %, so it has little cooling headroom.
- After Holding, the tuner still trims the board voltage in 5 mV steps, hours apart; the chip clock never changes after the start (see [Tuner behavior](#tuner-behavior)).
- Every start has a burst of chip errors (peaks of 66–93 %). The 30-second rate falls under 5 % within 171–280 s, but the 5-minute rate keeps the burst until 370–420 s. That is why the `high_error_rate` check waits out the startup grace and also requires the 30-second rate.
- The miner's tuner phase read `TUNE_STEPPING_UP` and the DVFS state `NORMAL` in every mode, including after Holding.
- Super ECO's run started with a miner restart on 2026-11-27 that was not sent from Home Assistant; the other three were restarted from Home Assistant on 2026-11-28.

![Hashrate and power in the first minutes after a miner restart, for each power mode (2026-11-16 runs)](docs/power-modes.svg)

## Power reading variation

Measured in Super ECO only, on one unit, from 2026-11-27 to 2026-12-12, on Web OS v2.1.3 and the v2.1.4 beta. **This is limited testing:** 11 runs of 1 to 90 hours, wall power on the last five only, and each kind of start tried one to four times. Treat it as an observation to confirm, not established behavior.

**What happens.** In some runs the reported hashboard power switches between two levels about 6–7 W apart (around 86 and 93 W), staying at each for minutes to hours, while hashrate, board voltage, fan and chip temperature stay the same. In other runs it holds one level, with 30-minute means within about ±1 W. In both kinds of run, single 15-second readings jump by several watts; the difference shows in 5- and 30-minute means.

**The wall meter does not follow the switches.** In the two switching runs measured with the smart plug, 30-minute means of hashboard power ranged 83.9–94.2 W while wall power stayed within 128.6–129.6 W, and the two were unrelated (r = 0.03 and 0.13). In the steady runs they moved together (5-minute means, r = 0.62–0.80). In the Dec 7–8 run, a coarser circuit meter (1–2 minute readings, a whole circuit minus a UPS's own reading) showed the same: when the hashboard read 6.0 W higher, the circuit read 3.5 W lower. So the switches appear to be in the reported hashboard power, not in what the miner draws. The cause is not known.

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

**The pattern so far:**

| What came before | Runs | Hashboard reading |
|---|---|---|
| A power cut, or a shutdown and power cycle | 4 | all steady |
| A restart or reboot in the same mode, from a steady run | 2 | both steady (one only 1 hour) |
| A mode change without a power cut | 4 | all switching |

This suggests that a mode change sets the reading switching, a restart in the same mode leaves it as it was, and a power cycle clears it. Each was seen only one to four times, on one unit, in Super ECO; the mode changes tried were the power-mode test sequences (through Eco, Balanced and Turbo) and single 5-minute detours to Turbo and to Eco.

- **Other modes:** not known. Their 60-minute windows in the tables show no switching, but they are short.
- **Averages:** whole-run averages of hashboard power were 87.4–90.5 W in switching runs and 88.5–90.0 W in steady ones, but any 30-minute window in a switching run can be off by about ±5 W. Wall power was about 1 W lower in the two switching runs (129.3–129.4 W against 130.3–130.9 W), with board voltage at 5.205–5.21 V against 5.225–5.235 V; whether that is linked is not known.
- **Room temperature** did not separate the two kinds of run: run means of 65.9–68.8 °F in the switching runs and 66.3–69.0 °F in the steady ones.
- **The tables above:** the v2.1.3 Super ECO window (Nov 27) fell in a switching run, which is why it reads low (see Variability). The v2.1.4 Super ECO windows are 1 hour each, too short to tell.

**In practice:** to compare power or efficiency, use 30-minute means over several hours, or a wall meter. If hashboard power swings after a mode change, FutureBit's shutdown (power menu, System, Shutdown; wait for the front light to go off), then switching off and on again restored steady readings both times here. FutureBit's guide advises against switching off and on again and again, so this is a test result, not a routine to follow.

## Tuner behavior
Measured on Web OS v2.1.3, 2026-11-27/28.

**DVFS log lines** (every ~3 s) are the only source of the active hashrate target, board voltage setpoint, fan PWM and tuner phase. The phase label stays at `TUNE_STEPPING_UP` (DVFS state `NORMAL`) in every preset, both while the tuner is still changing the voltage and after it settles, so it can't tell you whether tuning is done. `Tuning state` reports observed changes instead (Adjusting / Holding); the raw label is its `tuner_phase` attribute.

**Holding is not the end of tuning.** `Tuning state` reads Holding once the board voltage setpoint and chip clock (`osc`) have not changed for 10 minutes. After a start, the tuner settles in 23–34 minutes (Measured power modes), then keeps trimming the voltage in 5 mV steps, hours apart. Each step shows Adjusting again for 10 minutes. Measured 2026-11-27/28: Super ECO stepped 4 times in 23.5 h after its first Holding (5.18 to 5.20 V), Eco and Balanced once each in their 30-minute windows. The chip clock never changed after the start in any mode. The fan has its own controller that adjusts PWM continuously (for example 13–14 % in Super ECO), and `Tuning state` ignores it. One 30-second reading of 5.53 V in Super ECO, between two of 5.18 V, is unexplained: it fits both a brief voltage step and a stray log line.

## Pool failover
Measured on Web OS v2.1.3. Configuration from FutureBit's `apolloapi-v2` source at the v2.1.3 tag; timing from two forced failovers on 2026-11-29, with Home Assistant polling the miner every 15 seconds.

- **Two pools are used.** `configurator.js` passes the first two enabled pools (by their order in the dashboard's pool settings) to the miner as its primary (`-host`/`-port`) and backup (`-host2`/`-port2`). Further pools are not used. The miner has no command interface to switch pools while it runs.
- **It fails over when the primary stops answering. How fast depends on how the primary fails:**
  - **Pool stopped** (its software shut down, so connections are refused): the miner was on the backup **within about a minute** of the pool stopping. Its last share accepted by the primary came about a minute (45–75 seconds) before the switch was seen, and no shares went unanswered.
  - **Traffic silently dropped** (a firewall rule dropped the miner's packets without a reset, as a dead link or a lost route would): after the primary's last accepted share, the miner kept sending shares into the dead connection for 2 minutes (17 shares, none answered), then stopped sending, and was on the backup about **4.3 minutes** after that last accepted share.
- **It does not return to the primary by itself.** In both tests it stayed on the backup after the primary was back (5 and about 6 minutes, until it was sent back as below). On 2026-11-27, after a one-minute outage during a router update, it stayed on the backup for 16.6 hours until the miner was restarted. A miner restart always starts on the primary.
- **Losing the backup sends it back to the primary, without a restart.** With the primary answering and the miner's traffic to the backup pool's port blocked, it was back on the primary **4.3 and 4.5 minutes** after the block was created, in two tries (the firewall rule itself may take up to a minute to apply). This works as an automatic recovery: wait until the miner has been on the backup for a few minutes and the primary answers, block the backup for the miner until it is back, then remove the block. The integration does not do this itself, because it needs a router or firewall change; `Backup pool active` is the trigger to use.
- **Nothing else changes during a failover.** Through all four switches the miner kept hashing at about 8.0 TH/s, did not restart (miner uptime kept counting), and did not retune: tuning state, board voltage, chip clock, hashrate target and fan PWM stayed the same. The cost is the shares nobody credits while it moves: up to about 4.5 minutes of work when it has to time out, much less when the pool refuses connections.
- **Pool statistics are kept per pool.** The share counters in the miner's stats start from 0 on the backup and carry on from the primary's old totals when it returns. The miner's own `reconnections` counter read 0 after both tests (read on the primary; it was not recorded while on the backup), so it does not show a failover. Since v1.1.1 the integration counts a switch away from the primary in `Miner error count` (`Switched to backup pool`) by watching the active pool; it counted the second test's failover within one poll. `Backup pool active` compares that pool with the saved pool list.

[^controller]: **Controller card.** 8-core ARM (4× Cortex-A76, 4× Cortex-A55), 8 GB, no Node SSD: the Full Node's controller. The system identifies the unit as `Apollo 3`, so Web OS v2.1.4's Standard-only miner start-up option is not used. The controller's power is included in the wall readings.

[^plug]: **Smart plug.** TP-Link KP125M on Matter, a reading about every 10 s at 0.001 W resolution. TP-Link does not specify its measurement accuracy ([KP125M specifications](https://www.kasasmart.com/us/products/smart-plugs/kasa-smart-plug-slim-energy-monitoring-kp125m)).
