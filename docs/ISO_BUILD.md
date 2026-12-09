# Construire et récupérer FiveLab OS

## Principe

FiveLab OS est compilé sur GitHub Actions à partir de Bazzite Desktop KDE NVIDIA Open. L'installateur Anaconda et l'image FiveLab OS sont assemblés dans une image de démarrage interactive. Le choix du SSD est effectué dans Anaconda : rien ne doit effacer le SSD Windows automatiquement.

## Télécharger et créer la clé depuis Windows

Après une compilation réussie, une publication **FiveLab OS - Build N** apparaît dans l'onglet Releases :

1. Ouvrir [les dernières publications FiveLab OS](https://github.com/Mrexdev/fivelab-os/releases/latest).
2. Télécharger uniquement `FiveLab-USB-Creator.bat`.
3. Le copier sur une clé USB (ou dans le dossier Téléchargements).
4. Sous Windows, double-cliquer sur `FiveLab-USB-Creator.bat`.
5. Le programme télécharge les parties de l'image FiveLab OS, les assemble dans le dossier Téléchargements et vérifie le SHA-256.
6. Il télécharge puis ouvre la version portable officielle de Rufus.
7. Dans Rufus, sélectionner la clé USB correcte, choisir `FiveLab-OS.iso`, puis cliquer sur **Démarrer**.

Le programme ne choisit pas ni n'efface la clé USB à ta place : il faut vérifier le périphérique dans Rufus et confirmer l'écriture. Windows n'autorise pas le démarrage automatique d'un programme simplement parce qu'une clé USB vient d'être branchée ; il faut donc double-cliquer sur le fichier BAT.

## Installer FiveLab OS

1. Redémarrer le PC et ouvrir le menu de démarrage UEFI (souvent F8, F11, F12 ou Échap selon la carte mère).
2. Choisir la clé USB en mode UEFI.
3. Démarrer l'installateur Anaconda.
4. Choisir la langue, le clavier et le fuseau horaire.
5. Identifier le SSD destiné à FiveLab OS par son modèle et sa capacité.
6. Sélectionner uniquement ce SSD.
7. Relire le récapitulatif des partitions avant de confirmer : le disque choisi sera effacé.

Pour la meilleure protection de Windows, éteindre le PC et déconnecter physiquement son SSD pendant l'installation si cela est faisable sans risque.

## Images et mises à jour

- Image principale : `ghcr.io/mrexdev/fivelab-os:latest`
- Le paquet GHCR doit être rendu public pour permettre les mises à jour bootc anonymes : [Package settings](https://github.com/Mrexdev/fivelab-os/pkgs/container/fivelab-os).

## Limites de cette première version

- Bazzite Desktop KDE NVIDIA Open et les premiers outils FiveLab OS.
- Ce n'est pas encore le bureau Qt/QML complet, le thème Plasma définitif ni le Game Installer final.
- Le client FiveM n'est pas officiellement pris en charge sous Linux par Cfx.re. Garder Windows pour jouer à FiveM.
