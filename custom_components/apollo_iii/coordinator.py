"""Data update coordinators for the Apollo III Standard."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
import time
from typing import TYPE_CHECKING, Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import ApolloAPI, ApolloAPIError, ApolloAuthError
from .const import LOG_STALE_AFTER, STATS_MAX_CLOCK_SKEW, STATS_STALE_AFTER
from .logparse import entries, parse_dvfs

if TYPE_CHECKING:
    from .general_errors import GeneralErrorState
    from .restart_needed import RestartTracker

_LOGGER = logging.getLogger(__name__)


class ChangeTracker:
    """Track how long a value has gone unchanged, on HA's monotonic clock."""
    def __init__(self):
        self.value = None
        self.changed = None

    def age(self, value):
        now = time.monotonic()
        if self.changed is None or value != self.value:
            self.value, self.changed = value, now
        return now - self.changed


def _clock_skew(stamp):
    """Seconds between an ISO timestamp with offset and HA's clock, or None."""
    try:
        when = datetime.fromisoformat(stamp)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        return None
    return abs((dt_util.utcnow() - when).total_seconds())


def controller_utc_offset(stamp, utc_stamp):
    """The controller's UTC offset, from a local log stamp and a UTC timestamp.

    The miner log is stamped in the controller's local time, and the API's
    `timestamp` is UTC from the same clock, read moments later. Rounded to
    15 minutes, so a log line a few seconds or minutes old still gives the
    right offset. None if either is missing or the result is implausible.
    """
    try:
        local = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S")
        utc = datetime.fromisoformat(str(utc_stamp).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if utc.tzinfo is None:
        return None
    seconds = round((local - utc.replace(tzinfo=None)).total_seconds() / 900) * 900
    return timedelta(seconds=seconds) if abs(seconds) <= 14 * 3600 else None


def miner_fetcher(api):
    """get_miner plus staleness: the stats file can stop updating while the
    miner service still reports online, which would freeze every value."""
    tracker = ChangeTracker()
    was_stale = [None]

    async def fetch():
        data = await api.get_miner()
        stats = data.get("stats") or []
        first = stats[0] if stats and isinstance(stats[0], dict) else {}
        date = first.get("date")
        age = tracker.age(date)
        skew = _clock_skew(date)
        data["stats_unchanged_s"] = round(age)
        data["stale"] = (not date or age > STATS_STALE_AFTER
                         or skew is None or skew > STATS_MAX_CLOCK_SKEW)
        if data["stale"] != was_stale[0]:
            if data["stale"]:
                _LOGGER.debug("Miner stats are stale: date %s unchanged for %.0f s, %s s from HA's clock",
                              date, age, None if skew is None else round(skew))
            elif was_stale[0] is not None:
                _LOGGER.debug("Miner stats are updating again")
            was_stale[0] = data["stale"]
        intervals = (first.get("master") or {}).get("intervals") or {}
        _LOGGER.debug("Miner poll: service %s, %s GH/s (30 s), %s W, stats %s",
                      (data.get("online") or {}).get("status"),
                      (intervals.get("int_30") or {}).get("bySol"),
                      (first.get("master") or {}).get("boardsW"),
                      "stale" if data["stale"] else "fresh")
        return data

    return fetch


def log_fetcher(api):
    """Miner log snapshot plus parsed DVFS values and their staleness."""
    tracker = ChangeTracker()
    offset = None

    async def fetch():
        nonlocal offset
        data = dict(await api.get_miner_logs())
        items = entries(data.get("content"))
        dvfs = parse_dvfs(items)
        data["entries"] = items
        data["dvfs"] = dvfs
        data["dvfs_stale"] = (not dvfs.get("stamp")
                              or tracker.age(dvfs.get("stamp")) > LOG_STALE_AFTER)
        if not data["dvfs_stale"]:
            found = controller_utc_offset(dvfs.get("stamp"), data.get("timestamp"))
            if found is not None:  # timedelta(0) (a UTC controller) is falsy
                offset = found
        # Kept from the last fresh log, so it survives a stopped miner.
        data["utc_offset"] = offset
        _LOGGER.debug("Log snapshot: %d lines, %d entries; DVFS %s (target %s TH/s, %s V, phase %s)%s",
                      len((data.get("content") or "").splitlines()), len(items),
                      "stale" if data["dvfs_stale"] else "fresh", dvfs.get("target_ths"),
                      dvfs.get("voltage"), dvfs.get("tune"),
                      f"; tuner action: {dvfs['last_action']}" if dvfs.get("last_action") else "")
        return data

    return fetch


class ApolloCoordinator(DataUpdateCoordinator):
    """Polls one part of the miner API."""

    def __init__(self, hass, entry, api, name, interval, fetch, retain_one_failure=False):
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=f"Apollo III {name}",
            update_interval=timedelta(seconds=interval)
        )
        self.api = api
        self.fetch = fetch
        # Keep the last sample through one transient failure (controller stats).
        self.retain_one_failure = retain_one_failure
        self._consecutive_failures = 0
        self.last_success = None

    async def _async_update_data(self):
        try:
            result = await self.fetch()
            self._consecutive_failures = 0
            self.last_success = dt_util.utcnow()
            return result
        except ApolloAuthError as err:
            # Password changed on the miner: HA starts the reauth flow.
            raise ConfigEntryAuthFailed(str(err)) from err
        except ApolloAPIError as err:
            self._consecutive_failures += 1
            _LOGGER.debug("%s update failed (%d in a row): %s", self.name,
                          self._consecutive_failures, err)
            if self.retain_one_failure and self.data is not None and self._consecutive_failures == 1:
                _LOGGER.warning("Transient MCU polling failure; retaining last sample: %s", err)
                return self.data
            raise UpdateFailed(str(err)) from err


@dataclass
class ApolloData:
    """Runtime data for one config entry (entry.runtime_data)."""
    api: ApolloAPI
    miner: ApolloCoordinator
    mcu: ApolloCoordinator
    settings: ApolloCoordinator
    logs: ApolloCoordinator
    monitor: GeneralErrorState
    restart_tracker: RestartTracker


type ApolloConfigEntry = ConfigEntry[ApolloData]
