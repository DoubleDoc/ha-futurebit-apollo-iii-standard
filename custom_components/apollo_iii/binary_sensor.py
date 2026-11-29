"""Apollo III online state."""
from homeassistant.components.binary_sensor import BinarySensorEntity
from .general_errors import MinerFault
from .restart_needed import RestartNeeded
from .entity import ApolloEntity, active_pool, miner_stats, pool_endpoint, primary_and_backup  # noqa: F401

class MinerOnline(ApolloEntity, BinarySensorEntity):
    def __init__(self, entry, coordinator):
        super().__init__(entry, coordinator, "online")

    @property
    def is_on(self):
        # Online means the miner service is up AND its stats are still updating.
        return miner_stats(self.coordinator.data) is not None

    @property
    def extra_state_attributes(self):
        data = self.coordinator.data or {}
        return {"service_status": (data.get("online") or {}).get("status"),
                "stats_stale": data.get("stale"),
                "stats_unchanged_s": data.get("stats_unchanged_s")}

class BackupPoolActive(ApolloEntity, BinarySensorEntity):
    """On while the miner mines on its backup pool.

    The miner fails over to the backup when the primary is unreachable, but does
    not return by itself when the primary recovers (seen 2026-11-27: 16.6 hours
    on the backup until a restart). A miner restart starts it on the primary again.
    Compares the miner's active pool with the saved pool list, so it can be
    wrong if the pools were edited since the miner started.
    """
    def __init__(self, entry, miner, settings):
        super().__init__(entry, miner, "backup_pool_active")
        self.settings = settings

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(self.settings.async_add_listener(self._handle_coordinator_update))

    def _active(self):
        return active_pool(miner_stats(self.coordinator.data))

    @property
    def available(self):
        return super().available and self._active() is not None

    @property
    def is_on(self):
        primary, backup = primary_and_backup((self.settings.data or {}).get("pools"))
        active = self._active()
        if active is None or primary is None:
            return None
        if active == primary:
            return False
        if backup is not None and active == backup:
            return True
        return None  # neither: pools changed since the miner started

    @property
    def extra_state_attributes(self):
        primary, backup = primary_and_backup((self.settings.data or {}).get("pools"))
        show = lambda e: f"{e[0]}:{e[1]}" if e else None
        return {"active_pool": show(self._active()), "primary_pool": show(primary),
                "backup_pool": show(backup)}


async def async_setup_entry(hass, entry, async_add_entities):
    data = entry.runtime_data
    async_add_entities([MinerOnline(entry, data.miner), MinerFault(entry, data.monitor),
                        RestartNeeded(entry, data.restart_tracker),
                        BackupPoolActive(entry, data.miner, data.settings)])
