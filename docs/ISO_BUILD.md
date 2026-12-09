# Construire l'ISO FiveLab OS

## Ce que construit GitHub Actions

Le workflow `.github/workflows/build-iso.yml` suit ce pipeline :

1. Construire l'image FiveLab OS à partir de Bazzite Desktop KDE NVIDIA Open.
2. Publier cette image sur GHCR sous `ghcr.io/mrexdev/fivelab-os:latest`.
3. Construire un environnement d'installation Anaconda basé sur Fedora 45.
4. Générer une ISO `bootc-installer` qui embarque l'image FiveLab OS comme charge utile locale.
5. Calculer le SHA-256 et téléverser l'ISO dans les artefacts de l'exécution GitHub Actions.

L'installateur Anaconda doit proposer le choix du disque de destination. L'image cible est intégrée à l'ISO pour permettre l'installation initiale sans télécharger la charge utile pendant l'installation.

## Récupérer l'ISO

1. Ouvrir le dépôt GitHub FiveLab OS.
2. Aller dans **Actions → Build FiveLab OS ISO**.
3. Ouvrir l'exécution la plus récente dont le statut est **Success**.
4. Télécharger l'artefact `FiveLab-OS-ISO-*`.
5. Extraire l'archive pour récupérer le fichier `.iso` et `SHA256SUMS`.

Ne jamais flasher un artefact provenant d'un workflow en échec.

## Rendre les mises à jour bootc accessibles

L'image installée utilise `ghcr.io/mrexdev/fivelab-os:latest` comme origine pour les mises à jour bootc.

Le paquet GHCR est distinct du dépôt GitHub : publier une image liée à un dépôt lui fait hériter des autorisations du dépôt, mais pas automatiquement de sa visibilité. Pour permettre les mises à jour sans authentification depuis le PC installé, ouvrir la page du paquet `fivelab-os` dans **GitHub → Packages → Package settings** puis définir sa visibilité sur **Public**. Tant que le paquet est privé, les mises à jour nécessitent une authentification GHCR.

## Contenu de cette première version

- Bazzite Desktop KDE avec l'image NVIDIA Open destinée notamment à la RTX 3060.
- Les premiers fichiers FiveLab OS et le diagnostic matériel en lecture seule.
- Un installateur Anaconda qui intègre l'image FiveLab OS et permet de choisir le disque cible.
- Ce n'est pas encore le bureau Qt/QML complet, le thème Plasma définitif ni le Game Installer final.
- Le client FiveM n'est pas officiellement pris en charge sous Linux par Cfx.re. Garder Windows pour jouer à FiveM.

## Sécurité du disque

L'installation efface le disque choisi dans Anaconda. Avant de confirmer :

1. Sauvegarder les données importantes.
2. Vérifier le modèle et la capacité du SSD cible.
3. Ne pas sélectionner le SSD Windows.
4. Pour une protection supplémentaire, éteindre le PC et déconnecter physiquement le SSD Windows pendant l'installation si cela est faisable sans risque.

FiveLab OS ne partitionne ni ne formate les disques automatiquement en dehors de l'installateur interactif. Relire le récapitulatif Anaconda avant de valider.

## Liens utiles

- [Exécutions GitHub Actions](https://github.com/Mrexdev/fivelab-os/actions)
- [Image FiveLab OS sur GHCR](https://github.com/Mrexdev/fivelab-os/pkgs/container/fivelab-os)
- [Guide d'installation Rufus](../INSTALLATION_RUFUS_FR.md)
