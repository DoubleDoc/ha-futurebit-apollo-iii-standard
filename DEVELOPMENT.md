# Development

Notes for working on the integration. For using it, see [README.md](README.md).

## Repository layout

| Path | Purpose |
|---|---|
| `custom_components/apollo_iii/` | The integration (domain `apollo_iii`). This folder is what users install. |
| `custom_components/apollo_iii/translations/en.json` | UI strings and entity names. Custom integrations load these, not `strings.json`; keep the two identical. |
| `custom_components/apollo_iii/icons.json` | Entity icons, by translation key. |
| `tests/` | pytest suite; `tests/fixtures/` holds sanitized responses captured from a real miner. |
| `.github/workflows/` | CI: hassfest and HACS validation, and the test suite. |
| `custom_components/apollo_iii/brand/` | Local brand images (Home Assistant 2026.3+). |
| `hacs.json` | HACS metadata. |
| `deploy.sh` | Copies the integration into a local Home Assistant config for testing. |

## How it works

### Data sources
The miner runs FutureBit's Apollo Web OS (tested with v2.1.3), whose backend is ([apolloapi-v2](https://github.com/jstefanop/apolloapi-v2), `staging` branch for Apollo III; the UI is [apolloui-v2](https://github.com/jstefanop/apolloui-v2)). The integration talks to its GraphQL API at `http://<host>:5000/api/graphql`.

| Coordinator | Interval | Query | Auth |
|---|---|---|---|
| `miner` | 15 s | `Miner.online`, `Miner.stats` | none |
| `mcu` | 30 s | `Mcu.stats` (controller) | token |
| `settings` | 60 s | `Settings.read`, `Services.stats` | token |
| `logs` | 30 s | `Logs.read` (MINER) | token |

Login is `Auth.login(password)`, which returns a JWT. A wrong password is a GraphQL error with code `UNAUTHENTICATED` (`ApolloAuthError`), which starts Home Assistant's reauth flow. GraphQL introspection is disabled on the miner; use the typeDefs in apolloapi-v2.

### Miner quirks the code depends on
- **The MINER log is a screen snapshot,** not a file: `screen -X hardcopy` of the miner's terminal, about 25 lines, hard-wrapped at 80 columns. `logparse.py` joins wrapped lines. It scrolls in seconds, so the fault monitor uses the stats, not the log, as its main signal.
- **DVFS log lines** (every ~3 s) are the only source of the active hashrate target, board voltage setpoint, fan PWM and tuner phase. The phase label stays at `TUNE_STEPPING_UP` (DVFS state `NORMAL`) in every preset, both while the tuner is still changing the voltage and after it settles, so it can't tell you whether tuning is done. `Tuning state` reports observed changes instead (Adjusting / Holding, below); the raw label is its `tuner_phase` attribute.
- **Holding is not the end of tuning.** `Tuning state` reads Holding once the board voltage setpoint and chip clock (`osc`) have not changed for 10 minutes. After a start, the tuner settles in 23–34 minutes (Measured power modes), then keeps trimming the voltage in 5 mV steps, hours apart. Each step shows Adjusting again for 10 minutes. Measured 2026-11-27/28: Super ECO stepped 4 times in 23.5 h after its first Holding (5.18 to 5.20 V), Eco and Balanced once each in their 30-minute windows. The chip clock never changed after the start in any mode. The fan has its own controller that adjusts PWM continuously (for example 13–14 % in Super ECO), and `Tuning state` ignores it. One 30-second reading of 5.53 V in Super ECO, between two of 5.18 V, is unexplained: it fits both a brief voltage step and a stray log line.
- **Apollo III pool failover (Web OS v2.1.3):** `configurator.js` passes the first two enabled pools by `index` as `-host/-port` and `-host2/-port2`. The miner switches to the backup when the primary becomes unreachable, but does not switch back when the primary recovers; a miner restart starts it on the primary. On 2026-11-27 it stayed on the backup for 16.6 hours after a one-minute outage. The miner binary has no command interface to switch pools. `Backup pool active` compares the stats `pool.host`/`port` with `Pool.list`.
- **Slot-level `errors` / `errorRate` are always 0** on the Apollo III. Chip errors are in `master.intervals.int_*`.
- **Hashrate fields:** the `Hashrate` sensor reads `slots.int_0.ghs`; the fault monitor and the debug log use `master.intervals.int_30.bySol` (falling back to `ghs`). The two carry the same value. The 1 h average is `int_3600.bySol`. In `master.intervals`, `int_0` covers the whole miner run.
- **Settings apply only at miner start.** `Settings.update` rewrites the config file; the miner reads it once. `configurator.js` uses `minerHashrate` only in `custom` mode, spells Super ECO `supereco` on the command line, treats 0 or null fan values as unset, and lets a fixed PWM override the temperature target. `restart_needed.py` mirrors that logic.
- **No RTC on the controller:** after a reboot, NTP jumps the clock forward and `master.upTime` includes the jump.
- **Stats staleness:** `stats.date` updates about every 10 s; the dashboard treats more than 1 minute as inactive.
- **Chip frequency:** `master.osc` is the chip clock in MHz, fixed per power mode (see [Measured power modes](#measured-power-modes)); `int_30.chipSpeed` / `osc` stays about 930–945 hashes per clock. FutureBit's code calls the same value `frequency` and shows it in MHz on the older Apollos.
- **Hostname** is `futurebit-apollo-3` on every unit, so entries are keyed by the controller MAC (`Mcu.stats.network[eth0].mac`).

### Measured power modes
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
- After Holding, the tuner still trims the board voltage in 5 mV steps, hours apart; the chip clock never changes after the start (see Miner quirks).
- Every start has a burst of chip errors (peaks of 66–93 %). The 30-second rate falls under 5 % within 171–280 s, but the 5-minute rate keeps the burst until 370–420 s. That is why the `high_error_rate` check waits out the startup grace and also requires the 30-second rate.
- The miner's tuner phase read `TUNE_STEPPING_UP` and the DVFS state `NORMAL` in every mode, including after Holding.
- Super ECO's run started with a miner restart on 2026-11-27 that was not sent from Home Assistant; the other three were restarted from Home Assistant on 2026-11-28.

![Hashrate and power in the first minutes after a miner restart, for each power mode (2026-11-16 runs)](docs/power-modes.svg)

### Modules
| File | Role |
|---|---|
| `__init__.py` | Setup, unique-ID migration, title sync. |
| `const.py` | Poll intervals, fault thresholds and other constants. |
| `coordinator.py` | Coordinators, stats/log staleness, `ApolloData` (`entry.runtime_data`). |
| `api.py` | GraphQL client and queries. |
| `diagnostics.py` | Diagnostics download, with credentials, MACs, addresses and the pool user redacted. |
| `config_flow.py` | User, DHCP, reconfigure and reauth steps. |
| `logparse.py` | Screen-snapshot parsing and DVFS values. |
| `general_errors.py` | Fault monitor: stats conditions, events, log matching, incident counter. |
| `restart_needed.py` | Tracks the settings the running miner loaded. |
| `entity.py` | Base entity: unique IDs, translation keys, device info. |
| `sensor.py`, `binary_sensor.py`, `select.py`, `number.py`, `switch.py`, `button.py` | Entity platforms. |

## Local development

Installs normally come from HACS (GitHub releases). For testing a change before releasing it, `deploy.sh` copies `custom_components/apollo_iii` into a Home Assistant config folder, backing up the existing copy first. It does not restart Home Assistant; Python changes load only after a restart.

```sh
./deploy.sh                                            # defaults below
HA_CONFIG=/path/to/config BACKUP_DIR=/path/to/backups ./deploy.sh
```

| Variable | Default |
|---|---|
| `HA_CONFIG` | `/config` |
| `BACKUP_DIR` | `$HOME/apollo-iii-backups` |

Then check the configuration and restart Home Assistant (`ha core check` and `ha core restart` on Home Assistant OS).

On an install managed by HACS, a deployed test build replaces the HACS-installed files until the next HACS update; after releasing, update through HACS so it tracks the released version again.

### Entity names and translations
Entities have no hardcoded names: each sets a translation key (its unique-ID key, lowercased) and the name lives in `translations/en.json` under `entity.<platform>.<key>.name`. Select options and the tuning state are translated state keys. Add new entities to both translation files and, if they need an icon, to `icons.json`.

## Testing

The suite uses [pytest-homeassistant-custom-component](https://github.com/MatthewFlamm/pytest-homeassistant-custom-component), pinned in `requirements_test.txt` to the Home Assistant version it targets. That version needs **Python 3.14.2 or newer**; with an older Python, `pip` cannot find the pinned package.

```sh
python3.14 -m venv .venv && . .venv/bin/activate
pip install -r requirements_test.txt
pytest
```

`tests/conftest.py` provides `FakeMiner`, which answers the integration's GraphQL queries from `tests/fixtures/` and records settings updates and miner commands. Use it to simulate a wrong password (`fake_miner.password`), an unreachable miner (`fake_miner.unreachable`), or changed stats. To refresh the fixtures from a real miner, capture the four queries and replace every MAC, IP address and pool username before committing.

CI runs the tests, hassfest and the HACS validator on every push and pull request; the validators also run weekly (Mondays, 06:00 UTC).

## Releasing

1. Update `version` in `custom_components/apollo_iii/manifest.json` and add an entry to `CHANGELOG.md`.
2. Make sure CI is green.
3. Tag and publish a GitHub release named `vX.Y.Z` with the changelog entry as notes. HACS installs from releases.
