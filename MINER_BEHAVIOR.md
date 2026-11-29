# Apollo III Standard: measured performance and behavior

How one FutureBit Apollo III Standard actually behaves, measured through this integration: power modes, the tuner, start-up, and pool failover. These are observations of one unit, not FutureBit specifications. This integration is unofficial and not endorsed by FutureBit (see the [README](README.md)).

## Software and hardware measured

| | |
|---|---|
| Apollo software | **Web OS v2.1.3** (shown in the Apollo dashboard; the miner API does not report it) |
| Controller OS | Ubuntu 26.04 (as reported by the integration's `Operating system` sensor) |
| Hardware | One Apollo III Standard, one hashboard with 21 chips, at one room temperature |
| Integration | v1.0.7 (start-up runs, 2026-11-16), v1.0.10 (power modes, 2026-11-27/28), v1.1.0 (pool failover test, 2026-11-29) |

**Results can change with a new Web OS or miner release.** The tuner, power modes and pool handling are all in FutureBit's software, so a future release may give different numbers or behavior. Each section below says when it was measured. If you see different results, please [open an issue](https://github.com/DoubleDoc/ha-futurebit-apollo-iii-standard/issues) and include your Web OS version.

## Measured power modes
Measured on one Apollo III Standard (21 chips, Web OS v2.1.3) at one room temperature, re-measured on 2026-11-27/28. Each preset ran from a miner restart until `Tuning state` read Holding, then 30 more minutes. Steady state is the time-weighted mean of that 30-minute window, sampled every 15 s (about 120 samples), with ± one standard deviation. Board voltage and fan PWM come from the DVFS log.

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

Start-up, as miner uptime (measured 2026-11-16, fault monitor of integration v1.0.7):

| Mode | First hashes | Chip errors under 5 % (30 s) | Hashrate stable | Start-up errors cleared (5 min) | Peak chip errors | Fault raised |
|---|---|---|---|---|---|---|
| Super ECO | 50 s | 190 s | 190 s | 370 s | 66.6 % | no |
| Eco | 40 s | 210 s | 220 s | 400 s | 92.9 % | no |
| Balanced | 81 s | 171 s | 241 s | 401 s | 65.9 % | no |
| Turbo | 40 s | 280 s | 300 s | 420 s | 82.7 % | no |

- **Two kinds of "settled".** Hashrate is held at the preset's target and settles in 3–5 minutes ("Hashrate stable": every sample within 5 % of the steady hashrate, 30-second chip errors under 5 %). The tuner keeps lowering the board voltage for much longer: Holding came after 23–34 minutes. Power, efficiency, voltage, fan PWM and temperature are only settled after Holding. The first version of this table (2026-11-16) averaged about 3 minutes after the start-up errors cleared, so its voltage, power and efficiency were 3–10 % too high and its fan PWM 7–19 % too high.
- **Variability.** Within each 30-minute window, hashrate varies by 0.3–0.5 % (one standard deviation) and power and efficiency by 0.6–1.7 %; single readings reach further (for example Balanced power 232–259 W). Over longer periods power moves more. In 23.5 hours of Super ECO after Holding, split into 46 back-to-back 30-minute windows measured the same way as the table, the window means of power ranged 82.6–94.3 W and of efficiency 10.26–11.71 J/TH, while hashrate stayed within 8.035–8.062 TH/s and chip temperature and fan PWM were steady. The cause is not known. That is about −7 % to +6 % around the 23.5-hour means (88.8 W, 11.04 J/TH), a band about 13–14 % wide. Each mode above has only one 30-minute window, which can sit anywhere in such a band, so at other times its power and efficiency can differ from the value shown by up to about 14 %. Super ECO's table window (10.28 J/TH) was the second lowest of the 46.
- **Distribution.** All readings are kept in the tables. Tested at the 15 s poll interval (Jarque-Bera): efficiency in the Super ECO and Turbo windows is consistent with a normal distribution (p = 0.49 and 0.84). Eco and Balanced are not (p ≈ 0): each window has one reading far above the rest (Eco 14.52 J/TH at 174.2 W, Balanced 17.21 J/TH at 259.0 W, each with a dip in hashrate), and that single reading accounts for much of its standard deviation. Both came one poll before the window's only logged voltage step, but the 23.5-hour Super ECO data does not confirm a link (its voltage steps came with power changes of −1.5 to +8 W, and 22 of 23 one-poll power jumps over 8 W had no voltage step within 60 s), so the cause is not established. Over 23.5 hours, Super ECO efficiency is not normal either: it has two levels, around 10.65 and 11.45 J/TH, matching the hours-long power shifts, and neighbouring readings are strongly correlated (lag-1 r = 0.88).
- **Fan headroom.** "Fan PWM max" is the highest reading in the steady window and during warm-up (from one minute after the start, because the fan reports a start-up duty first). Super ECO to Balanced never exceed 53 %. Turbo pins the fan at 100 % during warm-up (from 6.5 to about 17 minutes) and settles at 84 %, so it has little cooling headroom.
- After Holding, the tuner still trims the board voltage in 5 mV steps, hours apart; the chip clock never changes after the start (see [Tuner behavior](#tuner-behavior)).
- Every start has a burst of chip errors (peaks of 66–93 %). The 30-second rate falls under 5 % within 171–280 s, but the 5-minute rate keeps the burst until 370–420 s. That is why the `high_error_rate` check waits out the startup grace and also requires the 30-second rate.
- The miner's tuner phase read `TUNE_STEPPING_UP` and the DVFS state `NORMAL` in every mode, including after Holding.
- Super ECO's run started with a miner restart on 2026-11-27 that was not sent from Home Assistant; the other three were restarted from Home Assistant on 2026-11-28.

![Hashrate and power in the first minutes after a miner restart, for each power mode (2026-11-16 runs)](docs/power-modes.svg)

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
