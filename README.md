# Orange Livebox Administration for Home Assistant — Wi-Fi, DHCP, DNS and firewall

[Français](#français) · [English](#english)

Unofficial Orange Livebox router management integration for Home Assistant using the local Sysbus interface, with Wi-Fi switches, DHCP reservations, DNS and firewall administration.

Pilotez localement votre box Orange Livebox depuis Home Assistant : réseaux Wi-Fi, SSID secondaires, DHCP, DNS, IPv6, pare-feu, appareils connectés et administration réseau.

[![Open the integration in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=rs77760&repository=ha-livebox-admin&category=integration)

## Français

Intégration communautaire et non officielle pour administrer une Livebox depuis Home Assistant, via son interface locale Sysbus.

## Installation

Version testée avec Home Assistant 2026.12.2. Installer et configurer d'abord l'intégration **Livebox**, puis copier `custom_components/livebox_admin` dans `config/custom_components`. Redémarrer Home Assistant, ajouter **Livebox Administration** et sélectionner la configuration Livebox existante.

## Fonctions

- Réseaux Wi-Fi principaux, secondaires et invités, SSID, canaux et filtrage MAC.
- Interrupteurs individuels avec des noms stables indépendants du SSID.
- DHCP, réservations, DNS, IPv6, règles de pare-feu, redirections, DynDNS, état des appareils et autres données selon les capacités de la box.
- Panneau d'administration réservé aux administrateurs et confirmation des modifications depuis ce panneau.

Les services `livebox_admin.read` et `livebox_admin.change` exposent les opérations compatibles avec le modèle. Certaines opérations varient selon le modèle et le firmware.

### Carte facultative

Le panneau de l'intégration est disponible directement. Pour l'intégrer à un tableau de bord, copier `lovelace/administration-livebox-card.js` dans `config/www/livebox_admin/`, ajouter la ressource JavaScript `/local/livebox_admin/administration-livebox-card.js`, puis créer une carte :

```yaml
type: custom:administration-livebox-card-v2
```

Références : [LiveboxMonitor](https://github.com/p-dor/LiveboxMonitor) et l'intégration Livebox de Home Assistant. Les modifications de réseau passent par l'API locale de la box. Ne pas exposer le panneau à des utilisateurs non administrateurs.

### Ajout depuis le Marketplace

Le lien ci-dessus ouvre la fiche du dépôt dans Home Assistant 2026.11 ou plus récent. Si le projet n’est pas encore présent, ajoutez-le en tant que dépôt personnalisé. La procédure d'installation manuelle reste disponible ci-dessus. Voir la [documentation Marketplace](https://www.home-assistant.io/integrations/marketplace/).

## English

### Features

- Manage primary, secondary and guest Wi-Fi networks, SSIDs, wireless channels and MAC filtering.
- Individual Wi-Fi switches with stable names independent of SSID changes.
- DHCP, reservations, DNS, IPv6, firewall rules, port forwarding, DynDNS and connected device information, depending on router capabilities.
- Administrator-only management panel, with confirmation before applying changes through the panel.
- Reuse the credentials and connection of the existing Livebox integration.

### Installation

Tested with Home Assistant 2026.12.2.

1. Install and configure the existing Livebox integration.
2. Copy `custom_components/livebox_admin` to `config/custom_components/`.
3. Restart Home Assistant.
4. Open Settings → Devices & services → Add integration, select Livebox Administration, and select your existing Livebox configuration.

The `livebox_admin.read` and `livebox_admin.change` actions expose supported operations. Availability depends on model and firmware; the integration does not claim support for every Livebox model.

### Optional dashboard card

The administration panel is available directly. For a dashboard, copy `lovelace/administration-livebox-card.js` to `config/www/livebox_admin/`, register `/local/livebox_admin/administration-livebox-card.js` as a JavaScript module and add the card shown above.

The router is accessed locally via Sysbus. Keep the administration panel restricted to administrator users. References: [LiveboxMonitor](https://github.com/p-dor/LiveboxMonitor) and Home Assistant's Livebox integration. This is a community project and is not affiliated with Orange.

### Support

For a bug report, include the Livebox model, firmware, Home Assistant version and relevant redacted errors. Do not share router passwords, public or private IP addresses, MAC addresses or network configuration.

### Marketplace installation

The badge above opens this repository in Home Assistant 2026.11 or later. Add it as a custom repository if needed; manual installation remains available. See the [Marketplace documentation](https://www.home-assistant.io/integrations/marketplace/).

---

Les logos et marques appartiennent à leurs titulaires respectifs et servent à identifier les produits compatibles. / Logos and trademarks belong to their respective owners and identify compatible products.
