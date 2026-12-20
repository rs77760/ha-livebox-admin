"""Local Livebox administration using the Sysbus API."""
import asyncio
from contextlib import asynccontextmanager

import aiohttp
from aiosysbus.exceptions import AiosysbusException
from homeassistant.exceptions import HomeAssistantError

DOMAIN = "livebox_admin"



def redact(value):
    """Keep credentials out of states, previews and service responses."""
    if isinstance(value, dict):
        return {key: redact(item) for key, item in value.items()
                if not any(term in key.lower() for term in ("password", "passphrase", "secret", "token", "contextid", "privatekey", "presharedkey", "wepkey", "wpakey", "pin"))}
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


class Livebox:
    def __init__(self, source):
        self.source = source
        self.lock = asyncio.Lock()

    @asynccontextmanager
    async def session(self):
        """Use the authenticated connection owned by Orange Livebox."""
        coordinator = getattr(self.source, "runtime_data", None)
        auth = getattr(getattr(coordinator, "api", None), "_auth", None)
        if auth is None:
            raise HomeAssistantError("L’intégration Orange Livebox doit être disponible")

        async def call(service, method, parameters=None):
            args = parameters if parameters is not None else {}
            if method.startswith(("get", "list")):
                try:
                    response = await auth.post(service, method, args)
                except AiosysbusException as exc:
                    # Some firmware methods are only exposed through Sysbus v4.
                    # This fallback is limited to consultation, never a mutation.
                    if not auth.session_token:
                        raise HomeAssistantError(f"Lecture indisponible : {service}.{method}") from exc
                    headers = {"X-Context": auth.session_token, "Authorization": f"X-Sah {auth.session_token}", "Content-Type": "application/x-sah-ws-4-call+json; charset=UTF-8"}
                    if auth._cookies:
                        headers["Cookie"] = ";".join(f"{key}={value}" for key, value in auth._cookies.items())
                    try:
                        async with auth.session.post(auth.base_url, json={"service": f"sysbus.{service}", "method": method, "parameters": args}, headers=headers, ssl=auth.verify_tls, timeout=aiohttp.ClientTimeout(total=15)) as raw:
                            raw.raise_for_status()
                            body = await raw.json(content_type=None)
                        response = body.get("result", body)
                    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
                        raise HomeAssistantError(f"Lecture indisponible : {service}.{method}") from err
            else:
                # Never use the library's automatic retry for a mutation.
                if not auth.session_token:
                    await auth.post("DeviceInfo", "get", {})
                headers = {"X-Context": auth.session_token, "Content-Type": "application/x-sah-ws-1-call+json; charset=UTF-8"}
                if auth._cookies:
                    headers["Cookie"] = ";".join(f"{key}={value}" for key, value in auth._cookies.items())
                try:
                    async with auth.session.post(auth.base_url, json={"service": service, "method": method, "parameters": args}, headers=headers, ssl=auth.verify_tls, timeout=aiohttp.ClientTimeout(total=40)) as result:
                        result.raise_for_status()
                        body = await result.json(content_type=None)
                    response = body.get("result", body)
                except (aiohttp.ClientError, TimeoutError, ValueError) as exc:
                    raise HomeAssistantError("Résultat de la commande inconnu. Relisez le réglage avant de réessayer.") from exc
            if not isinstance(response, dict) or response.get("errors") or response.get("error"):
                raise HomeAssistantError(f"Requête refusée : {service}.{method}")
            if response.get("status") is False and not method.startswith(("get", "list")):
                raise HomeAssistantError(f"Commande refusée : {service}.{method}")
            return response.get("data") if response.get("data") is not None else response.get("status")

        yield call

    async def read(self, service, method, parameters=None):
        async with self.lock, self.session() as call:
            return await call(service, method, parameters)

    async def wifi(self):
        async with self.lock, self.session() as call:
            return wifi_interfaces(await read_wifi_mibs(call))

async def read_wifi_mibs(call, guest=False):
    service = "NeMo.Intf.guest" if guest else "NeMo.Intf.lan"
    try:
        data = await call(service, "getMIBs", {"mibs": "base wlanradio wlanvap"})
        if isinstance(data, dict) and all(key in data for key in ("base", "wlanradio", "wlanvap")):
            return data
    except HomeAssistantError:
        pass
    result = {}
    for key in ("base", "wlanradio", "wlanvap"):
        data = await call(service, "getMIBs", {"mibs": key})
        if not isinstance(data, dict):
            raise HomeAssistantError(f"Lecture Wi-Fi indisponible : {key}")
        result[key] = data.get(key, data)
    return result


def wifi_interfaces(data):
    result = {}
    for key, vap in data["wlanvap"].items():
        base = data["base"].get(key, {})
        radio_key = next(iter(base.get("LLIntf", {})), None)
        radio = data["wlanradio"].get(radio_key, {})
        if radio_key and radio:
            result[key] = {"ssid": vap.get("SSID"), "enabled": base.get("Enable"), "broadcast": vap.get("SSIDAdvertisementEnabled"), "band": radio.get("OperatingFrequencyBand"), "channel": radio.get("Channel"), "security": vap.get("Security", {}).get("ModeEnabled"), "security_modes": vap.get("Security", {}).get("ModesAvailable"), "wps": vap.get("WPS", {}).get("Enable"), "radio": radio_key, "channel_auto": radio.get("AutoChannelEnable"), "bandwidth": radio.get("OperatingChannelBandwidth"), "filter": vap.get("MACFiltering", {}).get("Mode"), "mac_entries": [entry.get("MACAddress") for entry in (vap.get("MACFiltering", {}).get("Entry") or {}).values()]}
    return result


def wifi_payload(key, current, desired):
    """Address only one existing virtual AP; do not touch the radio or mode."""
    if key not in current:
        raise ValueError("Interface inconnue")
    previous = current[key]
    vap, enable = {}, {}
    for field in ("ssid", "broadcast", "enabled"):
        if field not in desired or desired[field] == previous[field]:
            continue
        value = desired[field]
        if field == "ssid":
            if not isinstance(value, str) or not 1 <= len(value.encode()) <= 32:
                raise ValueError("SSID invalide")
            vap["SSID"] = value
        elif type(value) is not bool:
            raise ValueError("Valeur booléenne attendue")
        elif field == "broadcast":
            vap["SSIDAdvertisementEnabled"] = value
        else:
            enable = {"Enable": value, "PersistentEnable": value, "Status": value}
    if "password" in desired:
        password = desired["password"]
        if not isinstance(password, str) or not 8 <= len(password) <= 63:
            raise ValueError("Mot de passe Wi-Fi invalide")
        vap["Security"] = {"KeyPassPhrase": password}
    if "security" in desired and desired["security"] != previous.get("security"):
        mode = desired["security"]
        supported = previous.get("security_modes") or []
        if isinstance(supported, str):
            supported = supported.split(",")
        if mode not in supported or "password" not in desired:
            raise ValueError("Sécurité non prise en charge ou nouveau mot de passe manquant")
        vap.setdefault("Security", {})["ModeEnabled"] = mode
    if "wps" in desired and desired["wps"] != previous.get("wps"):
        if type(desired["wps"]) is not bool:
            raise ValueError("WPS : une valeur booléenne est attendue")
        vap["WPS"] = {"Enable": desired["wps"]}
    if "filter" in desired:
        mode = desired["filter"]
        if mode not in ("Off", "WhiteList", "BlackList"):
            raise ValueError("Filtre MAC invalide")
        vap["MACFiltering"] = {"Mode": mode}
    if "mac_entries" in desired:
        import re
        entries = desired["mac_entries"]
        if not isinstance(entries, list) or not all(isinstance(item, str) and re.fullmatch(r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", item) for item in entries):
            raise ValueError("Liste d’adresses MAC invalide")
        vap.setdefault("MACFiltering", {})["Entry"] = {f"MAC{i+1}": {"MACAddress": mac} for i, mac in enumerate(entries)}
    radio = {}
    if "channel_auto" in desired and desired["channel_auto"] != previous.get("channel_auto"):
        if type(desired["channel_auto"]) is not bool:
            raise ValueError("Canal automatique : une valeur booléenne est attendue")
        radio["AutoChannelEnable"] = desired["channel_auto"]
    if "channel" in desired and desired["channel"] != previous.get("channel"):
        value = desired["channel"]
        if type(value) is not int or not 1 <= value <= 233:
            raise ValueError("Canal invalide")
        radio.update({"AutoChannelEnable": False, "Channel": value})
    if "bandwidth" in desired and desired["bandwidth"] != previous.get("bandwidth"):
        if desired["bandwidth"] not in ("Auto", "20MHz", "40MHz", "80MHz", "160MHz"):
            raise ValueError("Largeur de bande invalide")
        radio["OperatingChannelBandwidth"] = desired["bandwidth"]
    if radio and not previous.get("radio"):
        raise ValueError("Radio inconnue")
    return {**({"wlanvap": {key: vap}} if vap else {}), **({"penable": {key: enable}} if enable else {}), **({"wlanradio": {previous["radio"]: radio}} if radio else {})}







