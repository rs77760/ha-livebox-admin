"""Documented LiveboxMonitor API operations."""

READS = {
    "wifi": ("NeMo.Intf.lan", "getMIBs", {"mibs": "base wlanradio wlanvap"}),
    "guest_wifi": ("NeMo.Intf.guest", "getMIBs", {"mibs": "base wlanradio wlanvap"}),
    "wifi_status": ("NMC.Wifi", "get", {}),
    "dhcp": ("NMC", "getLANIP", {}),
    "dhcp_pools": ("DHCPv4.Server", "getDHCPServerPool", {}),
    "dhcp_reservations": ("DHCPv4.Server.Pool.default", "getStaticLeases", {}),
    "dhcp_guest": ("DHCPv4.Server.Pool.guest", "getStaticLeases", {}),
    "dhcpv6": ("DHCPv6.Server", "getDHCPv6ServerStatus", {}),
    "ipv6_prefixes": ("DHCPv6.Server", "getPDPrefixInformation", {}),
    "ipv6_leases": ("DHCPv6.Server", "getPDPrefixLeases", {}),
    "dhcp_logs": ("DHCPv4.Server.Stats", "getDoraCyclesDetails", {}),
    "dyndns": ("DynDNS", "getHosts", {}),
    "dyndns_status": ("DynDNS", "getGlobalEnable", {}),
    "dyndns_providers": ("DynDNS", "getServices", {}),
    "devices": ("Devices", "get", {"expression": "physical and !self and !voice"}),
    "firewall_ipv4": ("Firewall", "getFirewallLevel", {}),
    "firewall_ipv6": ("Firewall", "getFirewallIPv6Level", {}),
    "ping": ("Firewall", "getRespondToPing", {"sourceInterface": "data"}),
    "dmz": ("Firewall", "getDMZ", {}),
    "port_forwarding": ("Firewall", "getPortForwarding", {}),
    "protocol_forwarding": ("Firewall", "getProtocolForwarding", {}),
    "ipv6_pinhole": ("Firewall", "getPinhole", {}),
    "firewall_rules": ("Firewall", "getCustomRule", {}),
    "routes": ("NMC.LAN", "getStaticRoutes", {}),
    "orange_led": ("LEDs.LED.Orange", "get", {}),
    "white_led": ("LEDs.LED.White", "get", {}),
    "screen": ("Screen", "getShowWifiPassword", {}),
    "system": ("DeviceInfo", "get", {}),
    "memory": ("DeviceInfo.MemoryStatus", "get", {}),
    "wan": ("NMC", "getWANStatus", {}),
    "ipv6": ("NMC.IPv6", "get", {}),
    "backup": ("NMC.NetworkConfig", "get", {}),
    "upnp": ("UPnP-IGD", "get", {}),
    "interfaces": ("HomeLan.Interface", "get", {}),
}

# Explicit operations only; never execute arbitrary API methods.
WRITES = {
    "dhcp_reserve": ("DHCPv4.Server.Pool.default", "addStaticLease", ("MACAddress", "IPAddress")),
    "dhcp_remove": ("DHCPv4.Server.Pool.default", "deleteStaticLease", ("MACAddress",)),
    "dyndns_enable": ("DynDNS", "setGlobalEnable", ("enable",)),
    "dyndns_add": ("DynDNS", "addHost", ("service", "username", "hostname", "password")),
    "dyndns_remove": ("DynDNS", "delHost", ("hostname",)),
    "orange_led": ("LEDs.LED.Orange", "set", ("Brightness",)),
    "white_led": ("LEDs.LED.White", "set", ("Brightness",)),
    "screen": ("Screen", "setShowWifiPassword", ("Enable",)),
    "route_add": ("NMC.LAN", "addStaticRoute", None),
    "route_remove": ("NMC.LAN", "deleteStaticRoute", ("Name",)),
    "firewall_ipv4": ("Firewall", "setFirewallLevel", ("level",)),
    "firewall_ipv6": ("Firewall", "setFirewallIPv6Level", ("level",)),
    "port_forwarding": ("Firewall", "setPortForwarding", None),
    "ipv6_pinhole": ("Firewall", "setPinhole", None),
    "firewall_rule": ("Firewall", "setCustomRule", None),
    "backup": ("NMC.NetworkConfig", "launchNetworkBackup", ("delay",)),
}

READS.update({
    "traffic": ("HomeLan", "getWANCounters", {}),
    "guest_status": ("NMC.Guest", "get", {}),
    "wifi_schedule": ("PowerManagement", "getProfiles", {}),
    "reboot_history": ("NMC.Reboot.Reboot", "get", {}),
    "voice": ("VoiceService.VoiceApplication", "listTrunks", {}),
    "contacts": ("Phonebook", "getAllContacts", {}),
    "dect": ("DECT", "getPairingStatus", {}),
    "uplink": ("UplinkMonitor.DefaultGateway", "get", {}),
})
WRITES.update({
    "guest_enable": ("NMC.Guest", "set", ("Enable",)),
    "dhcp_setup": ("NetMaster.LAN.default.Bridge.lan", "setIPv4", None),
    "ping": ("Firewall", "setRespondToPing", ("sourceInterface", "service_enable")),
    "dmz_add": ("Firewall", "setDMZ", None),
    "dmz_remove": ("Firewall", "deleteDMZ", ("id",)),
    "port_remove": ("Firewall", "deletePortForwarding", ("id", "destinationIPAddress", "origin")),
    "protocol_forwarding": ("Firewall", "setProtocolForwarding", None),
    "protocol_remove": ("Firewall", "deleteProtocolForwarding", ("id",)),
    "pinhole_remove": ("Firewall", "deletePinhole", ("id", "origin")),
    "firewall_remove": ("Firewall", "deleteCustomRule", ("id", "chain")),
    "firewall_commit": ("Firewall", "commit", ()),
    "wake": ("WOL", "sendWakeOnLan", ("hostID", "broadcast")),
    "device_schedule": ("Scheduler", "addSchedule", None),
    "device_override": ("Scheduler", "overrideSchedule", ("type", "ID", "override")),
    "contact_add": ("Phonebook", "addContactAndGenUUID", ("contact",)),
    "contact_edit": ("Phonebook", "modifyContactByUniqueID", ("uniqueID", "contact")),
    "contact_remove": ("Phonebook", "removeContactByUniqueID", ("uniqueID",)),
    "backup_auto": ("NMC.NetworkConfig", "enableNetworkBR", ("state",)),
})

# Field definitions from Livebox 6 Sysbus documentation. Required fields are
# distinguished from optional fields so the editor can omit unspecified values.
FIELDS = {
    "dhcp_setup": {"Address": "ip!", "PrefixLength": "integer!", "DHCPEnable": "boolean!", "DHCPMinAddress": "ip!", "DHCPMaxAddress": "ip!", "LeaseTime": "integer", "DNSServers": "string", "NTPServers": "string", "DomainSearchList": "string", "Enable": "boolean", "AllowPublic": "boolean", "NATEnable": "boolean"},
    "port_forwarding": {"id": "string", "origin": "string!", "sourceInterface": "string!", "externalPort": "string", "internalPort": "string!", "destinationIPAddress": "ip!", "sourcePrefix": "string", "protocol": "string!", "enable": "boolean", "persistent": "boolean", "description": "string", "destinationMACAddress": "mac", "leaseDuration": "integer", "upnpv1Compat": "boolean"},
    "ipv6_pinhole": {"id": "string", "origin": "string!", "sourceInterface": "string!", "sourcePort": "string", "destinationPort": "string!", "destinationIPAddress": "ip!", "sourcePrefix": "string", "protocol": "string!", "ipversion": "integer", "enable": "boolean", "persistent": "boolean", "description": "string", "destinationMACAddress": "mac"},
    "firewall_rule": {"id": "string", "chain": "string", "action": "string!", "destinationPort": "string", "sourcePort": "string", "destinationPrefix": "string", "sourcePrefix": "string", "protocol": "string", "ipversion": "integer", "enable": "boolean", "description": "string", "destinationMAC": "mac", "sourceMAC": "mac", "persistent": "boolean"},
    "dmz_add": {"id": "string", "sourceInterface": "string!", "destinationIPAddress": "ip!", "sourcePrefix": "string", "enable": "boolean!"},
    "dhcp_reserve": {"MACAddress": "mac!", "IPAddress": "ip!"},
    "dhcp_remove": {"MACAddress": "mac!"},
    "orange_led": {"Brightness": "integer!"}, "white_led": {"Brightness": "integer!"},
    "guest_enable": {"Enable": "boolean!"}, "screen": {"Enable": "boolean!"},
    "dyndns_enable": {"enable": "boolean!"}, "backup_auto": {"state": "boolean!"},
    "backup": {"delay": "boolean!"}, "ping": {"sourceInterface": "string!", "service_enable": "boolean!"},
    "wake": {"hostID": "string!", "broadcast": "boolean!"},
    "device_override": {"type": "string!", "ID": "mac!", "override": "string!"},
    "wifi_schedule_set": {"profiles": "json!"},
}
READS.update({
    "dns_servers": ("DNS", "getDNSServers", {"flag": ""}),
    "lan_ipv4": ("NetMaster.LAN.default.Bridge.lan", "getIPv4", {}),
    "wifi_schedule": ("PowerManagement", "getProfiles", {"profiles": ["WiFi"]}),
    "wifi_stations": ("NeMo.Intf.vap2g0priv0", "getStationStats", {}),
})
WRITES.update({"wifi_schedule_set": ("PowerManagement", "setProfiles", ("profiles",))})


def validate_parameters(operation, parameters):
    import ipaddress
    import re
    fields = FIELDS.get(operation, {})
    if fields:
        mandatory = {name for name, kind in fields.items() if kind.endswith("!")}
        if not mandatory.issubset(parameters) or set(parameters) - set(fields):
            raise ValueError("Champs obligatoires manquants ou inconnus")
        for name, value in parameters.items():
            kind = fields[name].rstrip("!")
            if kind == "boolean" and type(value) is not bool:
                raise ValueError(f"{name} : une valeur booléenne est attendue")
            if kind == "integer" and type(value) is not int:
                raise ValueError(f"{name} : un entier est attendu")
            if kind == "string" and (not isinstance(value, str) or name in mandatory and not value.strip()):
                raise ValueError(f"{name} : texte invalide")
            if kind == "ip":
                ipaddress.ip_address(value)
            if kind == "mac" and (not isinstance(value, str) or not re.fullmatch(r"(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}", value)):
                raise ValueError(f"{name} : adresse MAC invalide")
            if kind == "json" and not isinstance(value, (dict, list)):
                raise ValueError(f"{name} : objet ou liste attendu")
    if operation in ("orange_led", "white_led") and not 0 <= parameters["Brightness"] <= 100:
        raise ValueError("La luminosité doit être comprise entre 0 et 100")
    if operation == "dhcp_setup":
        prefix = parameters["PrefixLength"]
        if not 0 < prefix <= 32:
            raise ValueError("Préfixe IPv4 invalide")
        network = ipaddress.IPv4Network(f"{parameters['Address']}/{prefix}", strict=False)
        start = ipaddress.IPv4Address(parameters["DHCPMinAddress"])
        end = ipaddress.IPv4Address(parameters["DHCPMaxAddress"])
        if start > end or start not in network or end not in network:
            raise ValueError("Plage DHCP invalide pour le sous-réseau")
