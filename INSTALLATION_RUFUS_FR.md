# Installer FiveLab OS depuis une clé USB (Rufus)

Cette première version est une image personnalisée de Bazzite Desktop KDE NVIDIA Open avec les premiers outils FiveLab OS. Elle n'intègre pas encore toute l'interface finale FiveLab.

## 1. Préparer

- Une clé USB de 16 Go minimum (son contenu sera effacé).
- Une sauvegarde de toutes les données du SSD destiné à FiveLab OS.
- Un SSD dédié à FiveLab OS, séparé du SSD Windows.

Pour la meilleure protection de Windows, éteindre le PC et déconnecter temporairement son SSD avant l'installation, si cela peut être fait sans risque.

## 2. Récupérer l'ISO

1. Ouvrir **GitHub → Mrexdev/fivelab-os → Actions**.
2. Ouvrir la dernière exécution de **Build FiveLab OS ISO** avec le statut **Success**.
3. Télécharger l'artefact `FiveLab-OS-ISO-*`.
4. Extraire l'archive pour obtenir le fichier ISO et son checksum SHA-256.

Ne jamais flasher un artefact issu d'une compilation en échec.

## 3. Écrire la clé avec Rufus

1. Brancher la clé USB.
2. Ouvrir Rufus et vérifier soigneusement le périphérique sélectionné : c'est la clé USB qui sera effacée.
3. Sélectionner l'ISO FiveLab OS.
4. Conserver les paramètres proposés par Rufus et suivre son mode d'écriture recommandé pour cette ISO.
5. Cliquer sur **Démarrer**.

## 4. Démarrer et installer

1. Redémarrer le PC et ouvrir le menu de démarrage UEFI (souvent F8, F11, F12 ou Échap selon la carte mère).
2. Choisir la clé USB en mode UEFI.
3. Démarrer l'installateur Anaconda.
4. Choisir la langue, le clavier et le fuseau horaire.
5. Dans l'étape de stockage, identifier le SSD destiné à FiveLab OS par son modèle et sa capacité.
6. Sélectionner uniquement ce SSD comme destination.
7. Examiner attentivement le récapitulatif des partitions et opérations avant de confirmer : le disque choisi sera effacé.

## 5. Choisir Windows ou FiveLab OS

Avec deux SSD distincts, utiliser le menu de démarrage UEFI de la carte mère pour choisir le SSD Windows ou le SSD FiveLab OS. Ne pas compter sur GRUB pour détecter automatiquement l'autre installation.

## 6. Mises à jour de FiveLab OS

FiveLab OS utilise l'image `ghcr.io/mrexdev/fivelab-os:latest` pour ses mises à jour bootc.

Après la première publication, ouvrir [le paquet FiveLab OS sur GitHub](https://github.com/Mrexdev/fivelab-os/pkgs/container/fivelab-os), puis **Package settings → Change visibility → Public** pour autoriser les mises à jour anonymes. Le dépôt GitHub public ne rend pas automatiquement le paquet GHCR public.

## Important

- Ne jamais sélectionner le SSD Windows dans l'installateur.
- Déconnecter temporairement le SSD Windows est la meilleure protection contre une erreur de sélection, si cela est faisable sans risque.
- Cette image cible actuellement les GPU NVIDIA modernes, dont la RTX 3060. Pour les PC AMD ou Intel, une variante adaptée devra être compilée.
- FiveM n'est pas officiellement pris en charge sous Linux : garder Windows pour FiveM.
