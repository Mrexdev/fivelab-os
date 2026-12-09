# FiveLab OS — prochain sprint

## Sprint H1 — détecter le PC et fiabiliser le premier démarrage

1. Lancer `scripts/hardware-report.sh` sur le PC cible et conserver le rapport.
2. Confirmer le modèle exact Ryzen 5, la quantité de RAM, les modèles/capacités de tous les SSD et la carte mère.
3. Valider que l'ISO choisie est Bazzite Desktop KDE avec variante NVIDIA moderne via le sélecteur officiel.
4. Préparer une clé USB de récupération et sauvegarder le SSD Windows.
5. Installer sur le SSD dédié, idéalement après déconnexion temporaire du SSD Windows.
6. Tester le pilote NVIDIA, les sorties vidéo, le réseau, le son, la veille/réveil et Steam.
7. Seulement après validation, poursuivre l'intégration de FiveLab Desktop et du Hub.

## Critères d'acceptation

- Aucun changement au SSD Windows.
- Démarrage Bazzite depuis son SSD dédié via le menu UEFI.
- `nvidia-smi` détecte la RTX 3060 12 Go.
- Le Hub affiche des métriques réelles, sans chiffres fictifs.
- Les actions Gaming ne changent pas des paramètres système sans consentement explicite.
- Le statut FiveM est présenté honnêtement comme non officiellement pris en charge sous Linux.
