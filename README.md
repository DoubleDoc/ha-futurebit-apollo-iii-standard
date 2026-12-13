# FutureBit Apollo III Standard for Home Assistant

A Home Assistant custom integration for the **FutureBit Apollo III Standard**, the miner-only Apollo III model (no Bitcoin node). On the Apollo III Full Node it covers the miner side only; see [Supported models](#supported-models). It reads the miner's local API and gives you its hashrate, power, temperatures, pool shares and health in Home Assistant, plus controls for mining, power mode and fans.

> [!IMPORTANT]
> **This is an unofficial, community-made integration.** It is not made, endorsed, sponsored or supported by FutureBit, and is not affiliated with FutureBit in any way. FutureBit and Apollo are names of FutureBit and its products, used here only to say which hardware this integration works with. Please don't contact FutureBit about this integration; [open an issue](https://github.com/DoubleDoc/ha-futurebit-apollo-iii-standard/issues) here instead. The integration's icon is an original design, not FutureBit's logo.

> Tested on one Apollo III Standard (a launch unit with the Full Node's controller; see [Tested unit](#tested-unit)) running **Web OS v2.1.3** (FutureBit's Apollo software), with Home Assistant 2026.10, and on the **Web OS v2.1.4 beta** with Home Assistant 2026.11 (integration v1.1.1: every sensor reporting, power-mode changes and restarts working; pool failover was tested on v2.1.3 only). Other Web OS versions may report data differently; if something looks wrong, please open an issue and include your Web OS version.

**How the miner actually behaves:** measured power, efficiency and temperatures for each power mode, tuner timing, start-up, and pool failover timing are in [MINER_BEHAVIOR.md](MINER_BEHAVIOR.md) (measured on Web OS v2.1.3; power modes also on the v2.1.4 beta).

## Features

- **Live mining data** every 15 seconds: hashrate (30 s and 1 h average), the hashrate target the miner is tuning to, power, current, board voltage, efficiency, chip speed and frequency, temperatures, fan speed and PWM, pool shares.
- **Health monitoring:** a `Miner fault` sensor and an incident counter that catch a stopped miner, frozen stats, zero or low hashrate, a high chip error rate, an unpowered hashboard, pool reconnections and unexpected restarts. A miner you stop on purpose is never a fault.
- **Controls:** start, stop and restart mining; choose the power mode (Super ECO, ECO, Balanced, Turbo, Custom); set the custom hashrate; choose the fan mode and its target.
- **Restart needed indicator:** the miner loads its settings only when it starts, so this shows when saved settings are not running yet.
- **Energy estimate** of the hashboard's consumption, for the Energy dashboard.
- **Discovery, reconfigure and re-authentication** built into the setup flow.

## Requirements

- A FutureBit Apollo III **Standard** (or the miner side of a Full Node, see below) on your network, with its Apollo web dashboard set up (you need the dashboard password). Tested with Web OS v2.1.3 and the v2.1.4 beta.
- Home Assistant 2026.3 or newer.

## Supported models

| Model | Support |
|---|---|
| **Apollo III Standard** (FBA40010, miner only) | Full support. This is the model the integration is built and tested on (see [Tested unit](#tested-unit)). |
| **Apollo III Full Node** (FBA40012, miner plus Bitcoin node) | Partial: the miner side only. The Full Node runs the same Apollo Web OS and miner API, so mining data, health monitoring and the miner controls apply. The Bitcoin node, its sync and peers, the built-in Solo Pool and the other node software are not shown or controlled. Not yet tested on a Full Node running its node; reports are welcome. |
| **Apollo I / Apollo II** (USB miners) | Not supported. They use different miner software and settings (voltage and frequency instead of a hashrate target and fan modes). |

### Tested unit

All testing uses one Apollo III Standard bought at launch. As a launch bonus, FutureBit fitted it with the Full Node's controller (8-core ARM, 8 GB memory) instead of the Standard's (4-core, 1 GB), with no Node SSD. Because of that controller, its system identifies the unit as `Apollo 3`, not `Apollo 3 Standard`, so it runs the Full Node's software load: for example, the Standard-only miner start-up option added in Web OS v2.1.4 is not used on it. The hashboard, fan and power supply are the same in both models, according to FutureBit's product guide. A Standard with the regular 4-core controller has not been tested; it uses the same miner API, but reports are welcome.

## Installation

The integration is listed in HACS and in the Home Assistant Marketplace, so you can find it by searching. How you install depends on your Home Assistant version. Home Assistant 2026.11 replaced HACS with the built-in **Marketplace**; existing HACS installs move over automatically when you update.

### Home Assistant 2026.11 and later (Marketplace)
1. Go to **Settings > Marketplace**. The first time, accept the warning about community projects.
2. Search for **FutureBit Apollo III Standard**, open it and select **Install**. No restart is needed.
3. The setup form opens. If you close it, add the integration later as described under [Configuration](#configuration).

Updates appear in the Marketplace and as an update entity. After updating, restart Home Assistant; a repair offers to do it for you.

### Home Assistant 2026.3 to 2026.10 (HACS)
1. In HACS, search for **FutureBit Apollo III Standard**, open it and select **Download**.
2. Restart Home Assistant.
3. Add the integration as described under [Configuration](#configuration).

Updates appear in HACS and as an update entity; restart Home Assistant after updating.

### From a custom repository (pre-release testing)
Use this only to test a version before it is released.
- **Marketplace:** select **Add from link** (top right), enter `DoubleDoc/ha-futurebit-apollo-iii-standard` and select **Add**. This needs a GitHub connection; follow the prompt to sign in with a code on GitHub. Then open it under **Custom repositories** and select **Install**.
- **HACS:** open the menu (three dots) > **Custom repositories**, add `https://github.com/DoubleDoc/ha-futurebit-apollo-iii-standard` with type **Integration**, then download it as above.

### Manual
1. Copy the `custom_components/apollo_iii` folder from this repository into your Home Assistant `config/custom_components/` folder.
2. Restart Home Assistant.
3. Add the integration as described under [Configuration](#configuration).

## Configuration

**Discovery:** Home Assistant usually finds the miner on your network by its hostname (`futurebit-apollo-*`) and offers it under **Settings > Devices & services**. Click **Add** and enter the dashboard password.

**Manually:** go to **Settings > Devices & services > Add integration**, search for **FutureBit Apollo III Standard**, and enter:

| Field | What to enter |
|---|---|
| Host | The miner's IP address or hostname, for example `192.168.1.50`. |
| API port | `5000`, unless you changed it. |
| Dashboard password | The password for the Apollo web dashboard. There is no username. |

**Later changes:**
- **New IP, port or password:** open the integration's menu (three dots) > **Reconfigure**. Leave the password blank to keep it.
- **Password changed on the miner:** Home Assistant shows a re-authentication prompt. Enter the new password.
- **Miner moved to a new IP:** on a wired connection, discovery updates it automatically. On Wi-Fi, Home Assistant shows the miner as discovered; enter the password and the existing entry is updated. Each miner is identified by its controller's wired MAC address, so it is never added twice.
- **More than one miner:** add each one the same way. Rename the new device (for example "Garage Apollo") so its entity names are easy to tell apart.

## Entities

### Controls
| Entity | Notes |
|---|---|
| Mining enabled (switch) | Starts or stops mining. Takes effect immediately. |
| Start / Stop / Restart miner (buttons) | Restart also applies saved settings. |
| Performance mode (select) | Super ECO, ECO, Balanced, Turbo, Custom. See the [measured power modes](MINER_BEHAVIOR.md#performance-by-power-mode) for each preset's hashrate, power and temperatures. |
| Fan mode (select) | Automatic, Temperature target, or Fixed PWM. |
| Custom mode target hashrate (number) | 5–20 TH/s. Used only in Custom mode. |
| Fan temperature target / Fan PWM target (numbers) | 40–80 °C / 10–100 %. Setting a PWM switches the fan to Fixed PWM. |

> **Settings take effect at the next miner restart.** The miner reads its settings only when it starts, and this integration never restarts it on its own. After changing the performance mode, custom hashrate or fan settings, `Restart needed` turns on; press **Restart miner** when you are ready. Its `pending_changes` attribute lists what will change.

### Sensors
| Group | Entities |
|---|---|
| Performance | Hashrate, Hashrate (1 h average), Hashrate target, Hashrate target setting, Chip speed, Chip frequency, Mining efficiency, Mining efficiency (1 h average) |
| Power | Hashboard power, Hashboard current, Board voltage, Hashboard energy (estimated) |
| Thermal | Hashboard temperature, Miner average temperature, Controller temperature, Miner fan speed, Fan PWM, Fan control setting |
| Pool | Pool accepted shares, Pool rejected shares |
| Health | Miner online, Miner fault, Restart needed, Backup pool active, Miner error count, Miner last error, Miner last error time, Miner last error category, Chip error rate (5 min), Miner service status, CPU usage |

**Diagnostic:** Tuning state (Adjusting / Holding), chip errors since miner start, maximum temperature, active hashboards, SPI errors, solutions, pool host, sent shares, miner uptime, controller boot time, operating system, CPU threads, load average, memory and disk usage.

> **Power is hashboard power, as in the Apollo dashboard.** FutureBit's product guide defines the dashboard's Power usage as the hashboard's power, not the whole unit at the wall: the power supply, controller and fan add to it, so a plug-in power meter reads higher. Its power figures for each mode (about 90, 150, 230 and 340 W from Super ECO to Turbo) are board-level and approximate (±10 %), and vary with room temperature, airflow and the individual unit. `Mining efficiency` is the dashboard's Watts per TH/s (W/TH, the same number as J/TH). FutureBit advises judging the miner by its 1 hour average once tuning has finished. On the tested unit in Super ECO, the wall reading is about 45 % above the hashboard power (130.6 W against 89.8 W, steady runs), and after a mode change the reported hashboard power can switch between two levels about 6–7 W apart while wall power stays the same ([Hashboard power reading variation](MINER_BEHAVIOR.md#hashboard-power-reading-variation); limited testing). FutureBit's targets and this unit's results: [Performance by power mode](MINER_BEHAVIOR.md#performance-by-power-mode).

Counters (shares, solutions, errors) and other numbers have a state class, so they graph and keep long-term statistics. `Miner uptime` is a duration shown in days and hours (new installs; on an existing install, choose **d** as its unit in the entity's settings). `Controller boot time` and `Miner last error time` are timestamps.

## How the health monitoring works

`Miner fault` is on while a problem lasts. `Miner error count` counts each problem once, and `Miner last error` says what it was. The checks, with how long each must last before it counts:

| Problem | Counts after |
|---|---|
| Miner not running although mining is enabled | 2 minutes |
| Miner stats stopped updating (frozen miner) | 1 minute |
| No hashrate (after 5 minutes of uptime) | 30 seconds |
| 5-minute hashrate below half of the target (after 15 minutes of uptime) | 5 minutes |
| Chip error rate above 5 %, over 5 minutes and still in the last 30 seconds (after 5 minutes of uptime) | 1 minute |
| Hashboard not powered | 1 minute |
| Pool reconnection | immediately |
| Miner switched from the primary pool to another pool (failover) | immediately |
| Miner restarted without anyone asking | immediately |

`Backup pool active` turns on while the miner mines on its backup pool (the second pool in the Apollo dashboard's pool settings). The miner switches to the backup when the primary pool stops answering (within about a minute if the pool is stopped, about 4 minutes if its traffic is silently dropped, in tests on Web OS v2.1.3), but it does not switch back by itself when the primary recovers. A miner restart starts it on the primary again; so does the backup becoming unreachable, in about 4–5 minutes without a restart, which can be automated with a temporary firewall rule. Its attributes show the active, primary and backup pools. The switch to the backup also counts in `Miner error count`; the return does not. Details: [Pool failover and recovery](MINER_BEHAVIOR.md#pool-failover-and-recovery).

Error messages that appear in the miner's log are also counted. A `no ASIC is detected for brd N` message (the hashboard's chips were not found at start) counts as a serious fault with category `asic`, once per miner start. Because the log is only a short snapshot that scrolls quickly, the same failure is also caught by the stats checks: an unpowered hashboard, or no hashrate after 5 minutes. A deliberately stopped miner, and restarts within 15 minutes of a start, stop, restart or setting change, are not faults.

## Known limitations

- **Preset hashrate targets** (Super ECO 8, ECO 12, Balanced 15, Turbo 18 TH/s) are published in FutureBit's product guide. `Hashrate target` shows the target the miner itself reports while running; the values measured on one miner are in [Performance by power mode](MINER_BEHAVIOR.md#performance-by-power-mode).
- **Miner uptime can read too long.** The controller has no real-time clock, so after a reboot its clock jumps forward when it syncs, and the miner's uptime includes that jump. The Apollo dashboard shows the same value.
- **Apollo III Full Node:** only the miner is covered; the Bitcoin node and pool software are not. **Apollo I/II:** not supported. See [Supported models](#supported-models).
- **Pool configuration** (URL, worker, password) can't be viewed or changed here and isn't tracked by `Restart needed`. `Pool host` shows only the pool currently in use.

## Troubleshooting

- **"Could not reach the Apollo API":** check the host and port, that the miner is on, and that Home Assistant can reach it (firewalls, VLANs).
- **"The miner rejected the password":** use the password you log in to the Apollo web dashboard with.
- **Entities unavailable:** the miner's stats have not updated for a minute, or Home Assistant cannot reach it. `Miner online` has `stats_stale` and `service_status` attributes to tell which.
- **Reporting a problem:** open an issue and attach the diagnostics file (device page > three dots > **Download diagnostics**). Passwords, MAC and IP addresses and the pool username are removed from it.
- **Debug logs:** go to **Settings > Devices & services > FutureBit Apollo III Standard**, open the menu (three dots) and choose **Enable debug logging**. Reproduce the problem, then choose **Disable debug logging**; Home Assistant downloads the log file. No restart is needed.
  To keep debug logging on across restarts instead, add this to `configuration.yaml` and restart. If you already have a `logger:` section, add only the `custom_components.apollo_iii` line under its `logs:`.
  ```yaml
  logger:
    logs:
      custom_components.apollo_iii: debug
  ```
  This changes only this integration's log level. Remove the line and restart when you are done.

## Authorship

This integration was built with **Claude**, Anthropic's AI model, working in Claude Code. Claude did the heavy lifting: since this repository was created at version 0.3.9, Claude wrote essentially all of the code, the tests, the CI setup and the documentation. That included auditing every sensor against the miner's API and FutureBit's open-source backend and dashboard code, finding and fixing the bugs that turned up, and rebuilding the fault monitor, setup flow and controls.

[DoubleDoc](https://github.com/DoubleDoc) directed the project: deciding what to build and how it should behave, reviewing the results, testing on a real Apollo III Standard, and making the release decisions. Versions before 0.3.9 predate this repository.

## More

- [CHANGELOG.md](CHANGELOG.md): version history.
- [MINER_BEHAVIOR.md](MINER_BEHAVIOR.md): measured power modes and miner behavior, with the Web OS version measured.
- [DEVELOPMENT.md](DEVELOPMENT.md): how the integration works, and how to develop and test it.
- License: [MIT](LICENSE).
