# Changelog

All notable changes to the FutureBit Apollo III Standard integration. Newest first.

## Unreleased
- Documentation only; the integration's behavior is unchanged.
- Tested on FutureBit's Web OS v2.1.4 beta (integration v1.1.1, Home Assistant 2026.11): every sensor reports, and power-mode changes and restarts work. Pool failover was tested on v2.1.3 only. The README lists the beta as tested.
- MINER_BEHAVIOR.md: all four power modes re-measured on the v2.1.4 beta, with 60-minute windows after the tuner settles and the v2.1.3 values alongside. Hashrate is 0.2–1.0 % higher; Balanced and Turbo settle 85–95 mV lower with about 2 % less power; Super ECO and Eco are within v2.1.3's drift. Turbo's warm-up fan stops at 80 % instead of 100 %, and the tuner took 26–36 minutes to settle (v2.1.3: 23–34).
- MINER_BEHAVIOR.md: a 31.7-hour Super ECO run on the v2.1.4 beta, with an efficiency histogram against 86.7 hours on v2.1.3. Hashrate held steady while power and efficiency shifted between two levels; v2.1.3 has shown both that and a single level.
- README: the tested unit is described. It is a launch Standard that FutureBit fitted with the Full Node's controller (8-core, 8 GB) and no Node SSD, so its system identifies it as `Apollo 3` and it runs the Full Node's software load. Models are named as in FutureBit's product guide: Standard (FBA40010) and Full Node (FBA40012, formerly called the Full Package here). A note explains that power is hashboard power, not wall power, as FutureBit defines it.
- MINER_BEHAVIOR.md: new section with FutureBit's published target hashrates and its guidance on reading the numbers, from its Apollo III Product Guide (Rev C, October 2026), with this unit's results alongside.
- MINER_BEHAVIOR.md: room temperature for every run, from a thermostat about 1 m from the miner. The v2.1.4 preset runs were about 4 °F (2.4 °C) warmer than the v2.1.3 ones. Room temperature does not explain the two Super ECO power levels.
- MINER_BEHAVIOR.md: wall power from a smart plug alongside the hashboard results. In Super ECO, from the three steady runs only (78.6 hours), the wall reads 130.57 ± 0.27 W against 89.75 ± 0.34 W hashboard (+45 %), 16.08 ± 0.04 J/TH at the wall against 11.05 ± 0.04 (± over 30-minute means). Eco, Balanced and Turbo were measured before the plug was fitted and have no wall figures. The plug's measurement accuracy is not specified by TP-Link (footnote, with a link to its specifications). A footnote describes the tested unit's controller card.
- MINER_BEHAVIOR.md: new "Power reading variation" section (limited testing, Super ECO, one unit). After a mode change the reported hashboard power can switch between two levels about 6–7 W apart while the wall meter, hashrate and voltage do not change; a power cycle restored steady readings both times, and a restart in the same mode did not change it.

## 1.1.1
- `Miner error count` now counts a pool failover (`Switched to backup pool`, category `pool`). The miner's own reconnection counter does not count a failover, so a forced failover test on 2026-11-29 went uncounted. The return to the primary is not counted. `Backup pool active` is unchanged.
- New [MINER_BEHAVIOR.md](MINER_BEHAVIOR.md): the measured power modes and tuner notes moved there from DEVELOPMENT.md, with the Web OS version they were measured on and new pool failover timing (about 4 minutes to fail over; it returns to the primary without a restart when the backup becomes unreachable). Linked early in the README.
- DEVELOPMENT.md: the miner's tuner phase label reads `TUNE_STEPPING_UP` in every preset, not only Super ECO.

## 1.1.0
- New `Backup pool active` binary sensor: on while the miner mines on its backup pool. The miner fails over to the backup when the primary is unreachable but doesn't return by itself, so this shows when a restart is needed to get back to the primary. It reads only the pool URLs and order from the API, never usernames or passwords; pool URLs are redacted from diagnostics.
- Numeric sensors that showed as text now graph and keep long-term statistics: pool accepted, rejected and sent shares, solutions, SPI errors and the miner error count are counters (`total_increasing`, they reset when the miner restarts); active hashboards and CPU threads are measurements.
- `Miner uptime` is now a duration and shows as days and hours on new installs. Existing installs keep seconds until you pick **d** as the unit in the entity's settings.
- `Controller boot time` is now a timestamp. The controller reports its local time without a zone, so its UTC offset is worked out from the miner log's timestamps.
- `Miner last error time` is now a timestamp.
- `Miner service status` and `Miner last error category` are now enums: fixed, translated states that automations can pick from. The state values themselves (`online`, `process` and so on) are unchanged.
- `Load average` is now the 1-minute load as a number (renamed `Load average (1 min)`), with the 5- and 15-minute loads and process counts as attributes.
- New brand icon: a chip with a pickaxe and a III, in FutureBit's crimson, silver and black. It is an original drawing and replaces the image cropped from FutureBit's logo. `docs/brand_icon.py` draws it.
- DEVELOPMENT.md: the measured power modes are re-measured after the tuner settles (23–34 minutes after a start), with ± one standard deviation, maximum fan PWM and a note on how power and efficiency drift over hours. The first table averaged a few minutes after start-up and overstated power, efficiency and fan PWM. New notes on tuning after Holding and on pool failover.
- README: new Supported models section. The Apollo III Full Package is partly supported (the miner side; not the Bitcoin node or pool software); the USB Apollo I/II are not supported.
- README: the install section now leads with searching HACS or the Marketplace, since the integration is in the default list. Adding it as a custom repository is kept for pre-release testing.

## 1.0.10
- Documentation only; the integration's behavior is unchanged.
- README: the health monitoring section names the `no ASIC is detected` error and how it is caught.

## 1.0.9
- Documentation only; the integration's behavior is unchanged.
- README: installation steps for the Home Assistant 2026.11+ Marketplace and for HACS on 2026.3 to 2026.10, including the restart and the step to add the integration.

## 1.0.8
- Documentation only; the integration's behavior is unchanged.
- DEVELOPMENT.md: measured chip frequency, hashrate, power, efficiency, temperatures, tuning values and start-up times for all four power modes, with start-up timings and charts, linked from the README.

## 1.0.7
- Fault monitor: a miner restart or power-mode change no longer counts as `High chip error rate`. The chips throw many errors while the miner tunes after a start, which kept the 5-minute error rate above 5 % for several minutes. The check now waits 5 minutes after a start, like the hashrate checks, and counts only while the 30-second rate is also above 5 %.

## 1.0.6
- `Chip frequency (osc)` is now `Chip frequency`, in MHz. Comparing Super ECO (409) with Eco (614) on a real miner showed that the hashrate per chip scales exactly with this value, about 932 hashes per clock, so it is the chip clock in MHz. It is set by the power mode. The entity ID is unchanged.
- Home Assistant may show a one-time repair because the sensor's long-term statistics gain a unit; choose to keep or delete the old data.

## 1.0.5
- Setup: a second setup for a miner that already has one open now shows a message instead of the raw reason `already_in_progress`.
- `Hashboard energy estimated` is renamed `Hashboard energy (estimated)` (display name only; the entity ID is unchanged).
- README: the debug logging YAML no longer sets `default:`; Home Assistant changes the overall log level only when `default:` is written, so the old advice could override a user's existing default.
- README: discovery updates a moved miner's IP automatically only on a wired connection (on Wi-Fi it asks for the password first), and the pool limitation is worded accurately (`Pool host` shows the pool in use).
- DEVELOPMENT.md: tests need Python 3.14.2 or newer; hashrate field sources, the module list (`const.py`, `entity.py`) and CI triggers corrected.

## 1.0.4
- Debug logging: routine miner polls are no longer timed twice (the coordinator already logs their duration).

## 1.0.3
- **Debug logging** for troubleshooting (integration page > Enable debug logging): logins, token refresh, setting changes, commands and slow API calls with their duration, a one-line summary of every miner poll and log snapshot (DVFS target, voltage, phase, tuner actions), stats going stale and recovering, fault-monitor decisions (condition started, counted, cleared; why a restart did or did not count), Restart needed snapshots and pending changes, tuner adjustments, and settings and commands sent from Home Assistant.
- Passwords, tokens, MAC addresses and the pool username are never logged.
- The README's debug logging instructions are rewritten (the YAML example was corrected again after 1.0.4).
- README: tested with Apollo Web OS v2.1.3.

## 1.0.2
- Repository published. HACS validation now runs with no ignored checks (brand images are found in `custom_components/apollo_iii/brand/`).
- README: authorship statement.
- No changes to the integration's behavior.

## 1.0.1
- Diagnostics: the miner's IP address is also removed from the entry title.

## 1.0.0
First stable release.
- **Diagnostics download** (device page > Download diagnostics), with the password, MACs, IP addresses and pool username redacted.
- Entity names, select options and the tuning state come from translations; icons from `icons.json`. Visible names are unchanged.
- Controls refresh the miner state immediately after a change, instead of up to 10 seconds later.
- Zero hashrate no longer also counts as "low hashrate".
- Code follows current Home Assistant conventions (`runtime_data`, separate coordinator module); legacy entity cleanup from pre-0.4 versions removed.
- Automated tests (45, 92 % coverage), and CI for tests, hassfest and HACS validation.
- MIT license.

## 0.5.1
- Named for the model it supports, the **Apollo III Standard** (miner only): integration name, device model, setup forms, and the default entry title "Apollo III Standard (<host>)". The device name stays "FutureBit Apollo III" so entity names stay short. Entity IDs and the `apollo_iii` domain are unchanged.
- GitHub repository renamed to `ha-futurebit-apollo-iii-standard`.
- Documentation split into a user README, this changelog, and DEVELOPMENT.md.

## 0.5.0: setup and configuration
- Setup form with labels and help text, a masked password field, and separate errors for a wrong password, an unreachable miner, and unexpected errors. No default IP.
- **Reconfigure** to change host, port or password, and **re-authentication** when the miner rejects the saved password.
- **DHCP discovery** by hostname `futurebit-apollo*`. For a miner already set up, discovery updates its IP automatically on a wired connection; on Wi-Fi it asks for the password first.
- Config entries are identified by the controller's MAC address instead of host:port. Existing entries are migrated at startup.
- The default entry title follows the host after Reconfigure or a discovery IP update; a renamed title is kept.

## 0.4.8
- Fix a Home Assistant deprecation (breaks in 2027.2): sensors no longer use the `group` attribute name, which HA now reserves for entity groups.
- `Tuning state` restores its watch start across HA restarts, so it no longer reads unknown for 10 minutes after each restart.

## 0.4.6 – 0.4.7
- New `Chip speed` (GH/s per chip) and `Chip frequency (osc)` (raw value; unit undocumented) sensors.

## 0.4.5
- `Tuning state` shows **Adjusting** or **Holding** from observed changes, instead of the miner's phase label, which stays at `TUNE_STEPPING_UP` indefinitely in Super ECO. The raw phase and related values are attributes.

## 0.4.2 – 0.4.4
- `Board voltage` shows 3 decimals. `Board voltage` and `Fan PWM` move to Sensors.
- New `Mining efficiency (1 h average)`: current power over the 1 h average hashrate, as the Apollo dashboard calculates it.

## 0.4.1
- The miner's uptime can include the controller's clock jump after boot (no RTC). The fault monitor's warm-up periods now also count from when HA saw the restart.

## 0.4.0
- **Fault monitor rebuilt.** The miner's log is only a ~25-line screen snapshot, so log matching alone missed most errors. The monitor now checks the miner stats every poll: miner not running, stats stopped updating, no hashrate, low hashrate against the target, high chip error rate, hashboard not powered, pool reconnections and unexpected restarts. A deliberately stopped miner is never a fault.
- **Stale stats:** miner sensors go unavailable, and `Miner online` turns off, when the stats stop updating. The energy estimate skips stale samples.
- **Error sensors fixed:** the slot-level error fields are always 0 on the Apollo III. `Chip error rate (5 min)` and `Chip errors since miner start` now read the master interval stats.
- **New sensors:** `Hashrate (1 h average)`, `Hashrate target`, `Tuning state`, `Board voltage`, `Fan PWM`.
- **`Restart needed`** binary sensor: settings load only at miner start, so this shows when saved settings are not running yet.
- **`Fan mode`** select: Automatic, Temperature target, or Fixed PWM.

## 0.3.10
- `Hashrate target setting` shows the target the miner actually uses (for example `Super ECO preset`); the stored custom hashrate applies only in Custom mode. The number entity is renamed `Custom mode target hashrate`.
- `Fan control setting` treats 0 as unset.

## 0.3.3 – 0.3.9
- Device "Visit" link uses the Apollo web portal on port 80.
- Local brand images (Home Assistant 2026.3+).
- Log-based miner fault monitoring, generalized in 0.3.9.
- Retired early v0.1/v0.2 entities are removed from the entity registry.
