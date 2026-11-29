"""Setup, entities, migration, reauth, unload and diagnostics."""
from __future__ import annotations

from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.diagnostics import get_diagnostics_for_config_entry

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.apollo_iii.const import DOMAIN
from custom_components.apollo_iii.diagnostics import async_get_config_entry_diagnostics

from .conftest import HOST, MAC, PASSWORD, PORT


async def setup(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_setup_creates_entities(hass: HomeAssistant, fake_miner, config_entry) -> None:
    await setup(hass, config_entry)
    assert config_entry.state is ConfigEntryState.LOADED
    stats = fake_miner.stats

    hashrate = hass.states.get("sensor.futurebit_apollo_iii_hashrate")
    assert hashrate is not None
    assert hashrate.attributes["friendly_name"] == "FutureBit Apollo III Hashrate"
    assert float(hashrate.state) == round(stats["slots"]["int_0"]["ghs"] * 0.001, 4)

    error_rate = hass.states.get("sensor.futurebit_apollo_iii_chip_error_rate_5_min")
    assert float(error_rate.state) == stats["master"]["intervals"]["int_300"]["errorRate"]

    assert hass.states.get("binary_sensor.futurebit_apollo_iii_miner_online").state == "on"
    assert hass.states.get("binary_sensor.futurebit_apollo_iii_miner_fault").state == "off"
    assert hass.states.get("binary_sensor.futurebit_apollo_iii_restart_needed").state == "off"
    assert hass.states.get("select.futurebit_apollo_iii_performance_mode").state == fake_miner.saved["minerMode"]
    assert hass.states.get("select.futurebit_apollo_iii_fan_mode").state == "auto"
    assert hass.states.get("sensor.futurebit_apollo_iii_hashrate_target").state == "8.0"
    assert hass.states.get("sensor.futurebit_apollo_iii_board_voltage").state == "5.195"
    assert hass.states.get("switch.futurebit_apollo_iii_mining_enabled").state == "on"

    entities = er.async_entries_for_config_entry(er.async_get(hass), config_entry.entry_id)
    assert len(entities) > 60
    unavailable = [e.entity_id for e in entities
                   if (s := hass.states.get(e.entity_id)) and s.state == "unavailable"]
    assert unavailable == []


async def test_chip_frequency_is_mhz(hass: HomeAssistant, fake_miner, config_entry) -> None:
    await setup(hass, config_entry)
    entity_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{config_entry.entry_id}_chip_freq_osc")
    state = hass.states.get(entity_id)
    assert state.state == "409"
    assert state.attributes["unit_of_measurement"] == "MHz"
    assert state.attributes["device_class"] == "frequency"
    assert state.attributes["friendly_name"].endswith("Chip frequency")


def _state(hass, config_entry, key):
    entity_id = er.async_get(hass).async_get_entity_id(
        "sensor", DOMAIN, f"{config_entry.entry_id}_{key}")
    return hass.states.get(entity_id)


async def test_counters_are_numeric(hass: HomeAssistant, fake_miner, config_entry) -> None:
    """Numeric sensors need a state class or unit, or HA shows them as text."""
    await setup(hass, config_entry)
    for key, state_class in (("pool_accepted", "total_increasing"), ("pool_rejected", "total_increasing"),
                             ("pool_sent", "total_increasing"), ("solutions", "total_increasing"),
                             ("spi_errors", "total_increasing"), ("hardware_errors", "total_increasing"),
                             ("miner_error_incidents", "total_increasing"),
                             ("active_boards", "measurement"), ("cpu_threads", "measurement")):
        state = _state(hass, config_entry, key)
        assert state.attributes.get("state_class") == state_class, key
        float(state.state)


async def test_miner_uptime_is_a_duration_in_days(hass: HomeAssistant, fake_miner, config_entry) -> None:
    await setup(hass, config_entry)
    state = _state(hass, config_entry, "miner_uptime")
    assert state.attributes["device_class"] == "duration"
    assert state.attributes["unit_of_measurement"] == "d"
    assert abs(float(state.state) - fake_miner.stats["master"]["upTime"] / 86400) < 0.01


async def test_controller_boot_time_uses_the_controller_offset(hass: HomeAssistant, fake_miner, config_entry) -> None:
    # Fixture: controller logs say 23:24:25 when its UTC timestamp is 04:24:25Z, so UTC-5.
    await hass.config.async_set_time_zone("Asia/Tokyo")  # HA's zone must not be used
    await setup(hass, config_entry)
    state = _state(hass, config_entry, "controller_uptime_raw")
    assert state.attributes["device_class"] == "timestamp"
    assert state.state == "2026-11-05T23:12:46+00:00"  # 18:12:46 at UTC-5


async def test_load_average_is_numeric(hass: HomeAssistant, fake_miner, config_entry) -> None:
    await setup(hass, config_entry)
    state = _state(hass, config_entry, "load_average")
    assert state.state == "3.06"
    assert state.attributes["state_class"] == "measurement"
    assert state.attributes["load_5_min"] == 1.6
    assert state.attributes["load_15_min"] == 0.81
    assert state.attributes["running_processes"] == 1
    assert state.attributes["total_processes"] == 489


async def test_last_error_time_is_a_timestamp(hass: HomeAssistant, fake_miner, config_entry) -> None:
    await hass.config.async_set_time_zone("America/New_York")
    await setup(hass, config_entry)
    state = _state(hass, config_entry, "miner_last_error_time")
    assert state.attributes["device_class"] == "timestamp"
    data = config_entry.runtime_data
    data.monitor.last_time = "2026-11-27T20:04:35"
    data.monitor.update()
    await hass.async_block_till_done()
    assert _state(hass, config_entry, "miner_last_error_time").state == "2026-11-28T01:04:35+00:00"


async def test_status_and_category_are_enums(hass: HomeAssistant, fake_miner, config_entry) -> None:
    await setup(hass, config_entry)
    status = _state(hass, config_entry, "service_status")
    assert status.attributes["device_class"] == "enum"
    assert status.attributes["options"] == ["online", "offline", "pending", "error"]
    assert status.state == "online"
    category = _state(hass, config_entry, "miner_last_error_category")
    assert category.attributes["device_class"] == "enum"
    assert "process" in category.attributes["options"]
    monitor = config_entry.runtime_data.monitor
    monitor.last_category = "not-a-category"
    monitor.update()
    await hass.async_block_till_done()
    assert _state(hass, config_entry, "miner_last_error_category").state == "unknown"


def _backup_pool(hass, config_entry):
    entity_id = er.async_get(hass).async_get_entity_id(
        "binary_sensor", DOMAIN, f"{config_entry.entry_id}_backup_pool_active")
    return hass.states.get(entity_id)


async def test_backup_pool_off_on_primary(hass: HomeAssistant, fake_miner, config_entry) -> None:
    await setup(hass, config_entry)
    state = _backup_pool(hass, config_entry)
    assert state.state == "off"
    assert state.attributes["active_pool"] == "192.0.2.10:2018"
    assert state.attributes["primary_pool"] == "192.0.2.10:2018"
    assert state.attributes["backup_pool"] == "backup.example.com:3334"


async def test_backup_pool_on_after_failover(hass: HomeAssistant, fake_miner, config_entry) -> None:
    fake_miner.stats["pool"]["host"] = "Backup.Example.com"
    fake_miner.stats["pool"]["port"] = 3334
    await setup(hass, config_entry)
    assert _backup_pool(hass, config_entry).state == "on"


async def test_backup_pool_unknown_when_pools_changed(hass: HomeAssistant, fake_miner, config_entry) -> None:
    fake_miner.stats["pool"]["host"] = "other.example.com"
    await setup(hass, config_entry)
    assert _backup_pool(hass, config_entry).state == "unknown"


async def test_pool_urls_redacted_in_diagnostics(hass: HomeAssistant, fake_miner, config_entry) -> None:
    await setup(hass, config_entry)
    diag = await async_get_config_entry_diagnostics(hass, config_entry)
    pools = diag["coordinators"]["settings"]["data"]["pools"]
    assert pools and all(p["url"] == "**REDACTED**" for p in pools)


async def test_stale_stats_make_miner_sensors_unavailable(hass: HomeAssistant, fake_miner, config_entry) -> None:
    fake_miner.stats["date"] = "2020-01-01T00:00:00+00:00"
    original = fake_miner.answer

    def frozen(query, variables):
        result = original(query, variables)
        if "Miner" in query and "stats" in query:
            result["data"]["Miner"]["stats"]["result"]["stats"][0]["date"] = "2020-01-01T00:00:00+00:00"
        return result

    fake_miner.answer = frozen
    await setup(hass, config_entry)
    assert hass.states.get("sensor.futurebit_apollo_iii_hashrate").state == "unavailable"
    online = hass.states.get("binary_sensor.futurebit_apollo_iii_miner_online")
    assert online.state == "off"
    assert online.attributes["stats_stale"] is True


async def test_wrong_password_starts_reauth(hass: HomeAssistant, fake_miner, config_entry) -> None:
    fake_miner.password = "changed-on-the-miner"
    config_entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.state is ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert [f["context"]["source"] for f in flows] == ["reauth"]


async def test_unreachable_miner_still_sets_up(hass: HomeAssistant, fake_miner, config_entry) -> None:
    fake_miner.unreachable = True
    await setup(hass, config_entry)
    assert config_entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.futurebit_apollo_iii_hashrate").state == "unavailable"


async def test_legacy_entry_migrates_unique_id_and_title(hass: HomeAssistant, fake_miner) -> None:
    entry = MockConfigEntry(domain=DOMAIN, unique_id=f"{HOST}:{PORT}", title="Apollo III (192.0.2.1)",
                            data={"host": HOST, "port": PORT, "password": PASSWORD})
    await setup(hass, entry)
    assert entry.unique_id == MAC
    assert entry.title == f"Apollo III Standard ({HOST})"


async def test_custom_title_is_kept(hass: HomeAssistant, fake_miner) -> None:
    entry = MockConfigEntry(domain=DOMAIN, unique_id=MAC, title="Garage Apollo",
                            data={"host": HOST, "port": PORT, "password": PASSWORD})
    await setup(hass, entry)
    assert entry.title == "Garage Apollo"


async def test_unload(hass: HomeAssistant, fake_miner, config_entry) -> None:
    await setup(hass, config_entry)
    assert await hass.config_entries.async_unload(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.state is ConfigEntryState.NOT_LOADED


async def test_diagnostics_redacts_secrets(hass: HomeAssistant, hass_client, fake_miner, config_entry) -> None:
    await setup(hass, config_entry)
    diag = await get_diagnostics_for_config_entry(hass, hass_client, config_entry)
    text = str(diag)
    assert PASSWORD not in text
    assert MAC not in text
    assert HOST not in text  # including the default title
    assert "bc1q" not in text
    assert diag["entry"]["data"]["password"] == "**REDACTED**"
    assert diag["coordinators"]["miner"]["last_update_success"] is True
    assert diag["fault_monitor"]["active_conditions"] == []
