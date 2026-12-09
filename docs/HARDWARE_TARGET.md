# Profil matériel cible — FiveLab OS

## Configuration connue

- GPU : AORUS GeForce RTX 3060 12 Go (architecture Ampere).
- CPU : AMD Ryzen 5 (référence exacte à relever).
- Installation : SSD interne dédié, distinct du disque Windows.
- Bureau : Bazzite Desktop KDE Plasma, pas l'édition Deck/HTPC.

## Image de base

Cible initiale : `ghcr.io/ublue-os/bazzite-nvidia-open:stable`.

La documentation Bazzite classe les cartes RTX (Turing et plus récentes) dans la famille d'images NVIDIA modernes `-nvidia-open`. L'image NVIDIA inclut les pilotes et les met à jour avec le système. Confirmer le choix final via le sélecteur d'image Bazzite au moment de figer une version, car les noms et variantes peuvent évoluer.

## Installation sur SSD séparé — procédure de sécurité

1. Sauvegarder les données importantes, y compris celles du SSD cible.
2. Identifier physiquement le SSD dédié par son modèle et sa capacité ; ne jamais se fier uniquement à `/dev/sda` ou `/dev/nvme0n1`, car ces noms peuvent changer.
3. Si possible, éteindre le PC et déconnecter temporairement le SSD Windows pendant l'installation de Bazzite. La documentation Bazzite recommande cette précaution pour éviter toute modification accidentelle du disque Windows.
4. Installer Bazzite sur le SSD dédié uniquement. L'installation efface les données du disque sélectionné.
5. Reconnecter le SSD Windows après installation et sélectionner l'OS via le menu de démarrage UEFI de la carte mère. Pour deux disques distincts, Bazzite recommande le menu UEFI plutôt que de compter sur GRUB pour détecter l'autre disque.
6. Tester démarrage, réseau, audio, veille/réveil, écrans, pilotes NVIDIA et jeux avant d'en faire le système quotidien.

**Aucune étape de partitionnement ou de formatage ne doit être automatisée par FiveLab OS.** L'utilisateur doit confirmer le modèle et la capacité du disque cible dans l'installateur.

## Ryzen 5

La famille Ryzen 5 est suffisante pour choisir la base x86_64, mais le modèle exact reste nécessaire pour affiner les tests de performances, la gestion énergétique et le diagnostic matériel. Relever le modèle via `lscpu` ou l'outil `scripts/hardware-report.sh`.

## FiveM

Le client FiveM n'est pas officiellement pris en charge sous Linux selon la FAQ Cfx.re. FiveLab OS peut intégrer un gestionnaire informatif, des raccourcis et une page de statut, mais ne doit pas afficher « prêt à jouer » sur Linux sans tests vérifiés et sans compatibilité confirmée. Pour jouer de manière fiable à FiveM, conserver Windows sur son SSD séparé et démarrer dessus via l'UEFI.
