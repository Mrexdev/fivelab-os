# Installer FiveLab OS depuis une clé USB (Rufus)

> Cette version est une image personnalisée de Bazzite KDE NVIDIA Open. Ce n'est pas encore la version finale avec toute l'interface FiveLab interactive.

## 1. Préparer

- Une clé USB de 16 Go minimum (son contenu sera effacé).
- Une connexion Internet pour télécharger l'ISO.
- Un SSD dédié à FiveLab OS. Sauvegardez ce SSD avant l'installation.
- Pour la protection maximale de Windows : éteignez le PC et débranchez temporairement le SSD Windows avant l'installation, si vous pouvez le faire sans risque.

## 2. Générer et récupérer l'ISO

L'archive contient le code et le workflow de compilation, pas un fichier ISO déjà compilé.

1. Créez un dépôt GitHub nommé `fivelab-os`.
2. Envoyez le contenu de cette archive à la racine du dépôt (le dossier `.github` doit être directement à la racine).
3. Dans GitHub, ouvrez **Actions** et autorisez les workflows si nécessaire.
4. Lancez **Build FiveLab OS ISO** avec **Run workflow** et cochez la confirmation.
5. Attendez la fin du workflow. Ne récupérez l'artefact que si le job est vert.
6. Téléchargez `FiveLab-OS-ISO-*` depuis la section Artifacts de l'exécution et extrayez l'archive pour obtenir le `.iso`.

## 3. Écrire la clé avec Rufus

1. Branchez la clé USB.
2. Ouvrez Rufus et vérifiez soigneusement que le périphérique sélectionné est bien la clé USB.
3. Sélectionnez le fichier ISO FiveLab OS.
4. Conservez les paramètres proposés par Rufus pour l'image ; si Rufus demande un mode d'écriture, choisissez le mode recommandé pour cette ISO ou le mode DD si le mode ISO ne démarre pas.
5. Cliquez sur **Démarrer**. La clé sera effacée.

## 4. Démarrer et installer

1. Redémarrez le PC et ouvrez le menu de démarrage UEFI (souvent F8, F11, F12 ou Échap selon la carte mère).
2. Choisissez la clé USB en mode UEFI.
3. Démarrez l'environnement live puis ouvrez l'installateur.
4. Choisissez la langue, le clavier et le fuseau horaire.
5. À l'écran des disques, identifiez le SSD destiné à FiveLab OS par son modèle et sa capacité.
6. Sélectionnez uniquement ce SSD. Le partitionnement automatique effacera le disque choisi.
7. Relisez le récapitulatif des opérations avant de confirmer l'installation.
8. À la fin, redémarrez et retirez la clé USB.

## 5. Choisir Windows ou FiveLab OS

Avec deux SSD distincts, utilisez de préférence le menu de démarrage UEFI de la carte mère pour choisir le SSD Windows ou le SSD FiveLab OS. Le menu GRUB peut ne pas détecter automatiquement l'autre installation sur un disque séparé.

## Important

- Ne sélectionnez jamais le SSD Windows dans l'installateur.
- Débrancher temporairement le SSD Windows est la meilleure protection contre une erreur de sélection, si cela est faisable.
- Cette image cible actuellement les GPU NVIDIA modernes, dont la RTX 3060. Pour les PC AMD ou Intel, une variante adaptée devra être compilée.
- Le client FiveM n'est pas officiellement pris en charge sous Linux : gardez Windows pour FiveM.
- Le workflow GitHub doit terminer avec succès avant de flasher l'ISO. Le kit ZIP n'est pas lui-même une ISO amorçable.
