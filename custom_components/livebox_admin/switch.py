"""Switches for existing private and guest Wi-Fi interfaces."""
from datetime import timedelta
from homeassistant.components.switch import SwitchEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator, UpdateFailed
from .client import read_wifi_mibs, wifi_interfaces, wifi_payload
import logging

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    client = entry.runtime_data

    async def refresh():
        networks = {}
        async with client.lock, client.session() as request:
            for guest in (False, True):
                try:
                    networks.update(wifi_interfaces(await read_wifi_mibs(request, guest)))
                except HomeAssistantError:
                    _LOGGER.debug("Wi-Fi interface list temporarily unavailable", exc_info=True)
        if not networks:
            raise UpdateFailed("Interfaces Wi-Fi indisponibles")
        return networks

    coordinator = DataUpdateCoordinator(hass, _LOGGER, name="Livebox Wi-Fi", update_interval=timedelta(seconds=60), update_method=refresh)
    await coordinator.async_config_entry_first_refresh()
    known = set()

    def discover():
        new = [WifiSwitch(coordinator, client, key, entry.entry_id) for key in coordinator.data if key not in known]
        known.update(entity.key for entity in new)
        if new:
            async_add_entities(new)

    discover()
    entry.async_on_unload(coordinator.async_add_listener(discover))


class WifiSwitch(CoordinatorEntity, SwitchEntity):
    _attr_icon = "mdi:wifi"

    def __init__(self, coordinator, client, key, entry_id):
        super().__init__(coordinator)
        self.client = client
        self.key = key
        net = coordinator.data[key]
        self._attr_unique_id = f"{entry_id}_{key}"
        band = str(net["band"]).replace("GHz", " GHz").replace("2.4", "2,4")
        role = "Invité" if "guest" in key else "Principal" if key.endswith("priv0") else "Secondaire"
        self._attr_name = f"Livebox Wi-Fi {band} — {role}"

    @property
    def available(self):
        return super().available and self.key in self.coordinator.data and isinstance(self.coordinator.data[self.key].get("enabled"), bool)

    @property
    def is_on(self):
        return self.coordinator.data.get(self.key, {}).get("enabled")

    @property
    def extra_state_attributes(self):
        return {key: value for key, value in self.coordinator.data.get(self.key, {}).items() if key in ("ssid", "band", "channel")}

    async def async_turn_on(self, **kwargs):
        await self._set_enabled(True)

    async def async_turn_off(self, **kwargs):
        await self._set_enabled(False)

    async def _set_enabled(self, enabled):
        async with self.client.lock, self.client.session() as request:
            networks = wifi_interfaces(await read_wifi_mibs(request, "guest" in self.key))
            if self.key not in networks:
                raise HomeAssistantError("Interface Wi-Fi indisponible")
            payload = wifi_payload(self.key, networks, {"enabled": enabled})
            if payload:
                await request("NeMo.Intf.lan", "setWLANConfig", {"mibs": payload})
        await self.coordinator.async_request_refresh()
        if not self.available or self.is_on is not enabled:
            raise HomeAssistantError("État final non confirmé par la Livebox")
