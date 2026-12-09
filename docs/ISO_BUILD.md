# FiveLab OS Live USB

## Ce que construit le workflow

Le workflow GitHub Actions :

1. Construit l'image système FiveLab OS basée sur Bazzite Desktop KDE NVIDIA Open.
2. Construit une variante Live qui ajoute `dracut-live` et `livesys-scripts`.
3. Reconstruit l'initramfs avec `dmsquash-live` et `dmsquash-live-autooverlay`.
4. Utilise Titanoboa pour produire une ISO Live bootable.
5. Calcule le SHA-256, découpe l'image en parties adaptées aux téléchargements GitHub et publie le programme USB Creator.

La session utilise une couche de travail temporaire en RAM. Ce n'est pas un installateur : aucune étape ne partitionne ou ne formate un disque interne.

## Télécharger et créer la clé depuis Windows

Après une Release réussie :

1. Ouvrir [la dernière Release FiveLab OS](https://github.com/Mrexdev/fivelab-os/releases/latest).
2. Télécharger `FiveLab-USB-Creator.bat`.
3. Le lancer sous Windows.
4. Le programme télécharge les parties de l'ISO, les assemble dans Téléchargements et vérifie le SHA-256.
5. Il ouvre Rufus.
6. Dans Rufus, sélectionner la clé USB correcte, choisir `FiveLab-OS.iso`, puis cliquer sur **Démarrer**.

Le simple branchement d'une clé USB ne lance pas un programme automatiquement sur Windows. Il faut double-cliquer sur le fichier BAT. Rufus efface la clé sélectionnée : vérifier le périphérique avant de confirmer.

## Démarrer FiveLab OS Live

1. Laisser la clé USB branchée.
2. Redémarrer le PC et ouvrir le menu de démarrage UEFI (souvent F8, F11, F12 ou Échap).
3. Choisir la clé USB.
4. Sélectionner **Démarrer FiveLab OS Live (session RAM)**.
5. Le bureau KDE se lance depuis la clé.

Les données de la session Live disparaissent à l'arrêt. Aucun SSD interne n'est sélectionné par un installateur, car cette édition n'en contient pas.

## Limites de cette première version

- Bazzite Desktop KDE NVIDIA Open avec les premiers éléments de personnalisation FiveLab.
- Ce n'est pas encore le bureau Qt/QML complet, le thème Plasma définitif ni le Game Installer final.
- Les performances en mode Live peuvent différer d'une installation sur SSD.
- Le client FiveM n'est pas officiellement pris en charge sous Linux par Cfx.re. Garder Windows pour jouer à FiveM.

## Liens utiles

- [Exécutions GitHub Actions](https://github.com/Mrexdev/fivelab-os/actions)
- [Dernière Release FiveLab OS](https://github.com/Mrexdev/fivelab-os/releases/latest)
- [Dépôt FiveLab OS](https://github.com/Mrexdev/fivelab-os)
