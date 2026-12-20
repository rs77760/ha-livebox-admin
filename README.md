# Livebox Administration pour Home Assistant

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
