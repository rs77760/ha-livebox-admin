"""Livebox administration setup and admin-only actions."""
from pathlib import Path
import re
import hashlib
import json
import secrets
import time
import voluptuous as vol
from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.service import async_register_admin_service
from .client import DOMAIN, Livebox, redact, wifi_interfaces, wifi_payload, read_wifi_mibs
from .operations import READS, WRITES, FIELDS, validate_parameters


async def async_setup_entry(hass, entry):
    source = hass.config_entries.async_get_entry(entry.data["source"])
    if source is None or source.domain != "livebox":
        raise HomeAssistantError("Intégration Livebox introuvable")
    client = Livebox(source)
    # Other Home Assistant integrations continue even when the box is offline.
    entry.runtime_data = client
    coordinator = getattr(source, "runtime_data", None)
    existing = getattr(coordinator, "data", None) or {}
    nmc = existing.get("nmc") or {}
    if not nmc.get("OfferType"):
        try:
            nmc = await client.read("NMC", "get") or {}
        except HomeAssistantError:
            nmc = {}
    pro = "PRO" in str(nmc.get("OfferType", "")).upper()
    wifi_snapshots = {}
    wifi_timestamps = {}
    previews = {}

    async def read(call):

        operation = call.data["operation"]
        if operation == "routes" and not pro:
            return {"result": "Table de routage statique réservée à la Livebox Pro."}
        service, method, parameters = READS[operation]
        if operation in ("wifi", "guest_wifi"):
            async with client.lock, client.session() as request:
                data = wifi_interfaces(await read_wifi_mibs(request, operation == "guest_wifi"))
                wifi_snapshots[operation] = data
                wifi_timestamps[operation] = time.monotonic()
        elif operation == "dns_servers":
            lan = await client.read("NetMaster.LAN.default.Bridge.lan", "getIPv4")
            wan = await client.read("NMC", "getWANStatus")
            data = {"DNS configurés sur le LAN": lan.get("DNSServers") or "Automatique", "DNS Internet": wan.get("DNSServers") or "Indisponible"}
        else:
            data = await client.read(service, method, parameters)
        return {"result": redact(data)}

    async def change(call):

        operation = call.data["operation"]
        if operation in ("route_add", "route_remove") and not pro:
            raise HomeAssistantError("Table de routage statique réservée à la Livebox Pro.")
        parameters = dict(call.data["parameters"])
        apply = call.data["apply"]
        user = call.context.user_id
        if apply and call.data.get("confirmation") != "APPLIQUER":
            raise HomeAssistantError("Confirmation APPLIQUER nécessaire")
        async def prepare(request=None):
            nonlocal parameters
            if operation in ("wifi", "guest_wifi"):
                key = parameters.pop("interface", None)
                if request is not None:
                    wifi_snapshots[operation] = wifi_interfaces(await read_wifi_mibs(request, operation == "guest_wifi"))
                    wifi_timestamps[operation] = time.monotonic()
                wifi_snapshot = wifi_snapshots.get(operation)
                if wifi_snapshot is None or time.monotonic() - wifi_timestamps[operation] > 300:
                    raise HomeAssistantError("Actualisez la liste des réseaux Wi-Fi avant la simulation")
                try:
                    payload = wifi_payload(key, wifi_snapshot, parameters)
                except ValueError as exc:
                    raise HomeAssistantError(str(exc)) from exc
                return "NeMo.Intf.lan", "setWLANConfig", {"mibs": payload}
            if operation in ("device_name", "dns_name"):
                key = parameters.get("device")
                name = parameters.get("name")
                if not isinstance(key, str) or not re.fullmatch(r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", key) or not isinstance(name, str) or not name:
                    raise HomeAssistantError("Appareil ou nom invalide")
                payload = {"name": name}
                if operation == "dns_name":
                    payload["source"] = "dns"
                return "Devices.Device." + key, "setName", payload
            service, method, keys = WRITES[operation]
            if keys is not None and set(parameters) != set(keys):
                raise HomeAssistantError("Paramètres attendus : " + ", ".join(keys))
            try:
                validate_parameters(operation, parameters)
            except (ValueError, TypeError) as exc:
                raise HomeAssistantError(str(exc)) from exc
            return service, method, parameters

        def fingerprint(service, method, payload):
            return hashlib.sha256(json.dumps([service, method, payload], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        if not apply:
            async with client.lock:
                service, method, payload = await prepare()
            token = secrets.token_urlsafe(24)
            now = time.monotonic()
            for old in list(previews):
                if previews[old][0] < now:
                    previews.pop(old)
            previews[token] = (now + 300, user, fingerprint(service, method, payload))
            return {"status": "Simulation", "service": service, "method": method, "parameters": redact(payload), "preview_token": token}
        async with client.lock:
            preview = previews.pop(call.data.get("preview_token", ""), None)
            if not preview or preview[0] < time.monotonic() or preview[1] != user:
                raise HomeAssistantError("Simulation manquante ou expirée. Relancez la simulation.")
        async with client.lock, client.session() as request:
            service, method, payload = await prepare(request)
            if fingerprint(service, method, payload) != preview[2]:
                raise HomeAssistantError("La configuration a changé. Relancez la simulation.")
            if operation in ("wifi", "guest_wifi") and not payload["mibs"]:
                return {"status": "Aucun changement"}
            result = await request(service, method, payload)
            wifi_snapshots.clear()
            wifi_timestamps.clear()
            return {"status": "Requête envoyée", "result": redact(result)}

    async_register_admin_service(hass, DOMAIN, "read", read, schema=vol.Schema({vol.Required("operation"): vol.In(READS)}), supports_response=SupportsResponse.ONLY)
    async_register_admin_service(hass, DOMAIN, "change", change, schema=vol.Schema({vol.Required("operation"): vol.In(["wifi", "guest_wifi", "device_name", "dns_name", *WRITES]), vol.Required("parameters"): dict, vol.Optional("apply", default=False): bool, vol.Optional("confirmation"): str, vol.Optional("preview_token"): str}), supports_response=SupportsResponse.ONLY)
    if not hass.data.get(DOMAIN + "_static"):
        await hass.http.async_register_static_paths([StaticPathConfig("/livebox-admin-assets", str(Path(__file__).parent / "frontend"), False)])
        hass.data[DOMAIN + "_static"] = True
    await panel_custom.async_register_panel(hass, webcomponent_name="livebox-admin-panel", frontend_url_path="livebox-admin", sidebar_title="Livebox", sidebar_icon="mdi:router-wireless", module_url="/livebox-admin-assets/panel.js?v=9", require_admin=True, config={"reads": list(READS), "fields": FIELDS, "pro": pro, "writes": {**{name: keys for name, (_, _, keys) in WRITES.items()}, "device_name": ("device", "name"), "dns_name": ("device", "name")}})
    await hass.config_entries.async_forward_entry_setups(entry, ["switch"])
    return True


async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, ["switch"]):
        return False
    frontend.async_remove_panel(hass, "livebox-admin")
    hass.services.async_remove(DOMAIN, "read")
    hass.services.async_remove(DOMAIN, "change")
    return True








