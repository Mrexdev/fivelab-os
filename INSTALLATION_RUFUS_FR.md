# Tester FiveLab OS depuis une clé USB

Cette édition est une **Live USB** : elle démarre le bureau FiveLab OS depuis la clé et conserve les modifications de la session dans une couche temporaire en RAM. Elle ne contient pas d'installateur.

## 1. Créer la clé

1. Depuis la [dernière Release FiveLab OS](https://github.com/Mrexdev/fivelab-os/releases/latest), télécharger `FiveLab-USB-Creator.bat`.
2. Double-cliquer dessus sous Windows.
3. Le programme télécharge et assemble l'ISO, vérifie son SHA-256, puis ouvre Rufus.
4. Dans Rufus, vérifier que le périphérique sélectionné est la bonne clé USB.
5. Sélectionner `FiveLab-OS.iso` puis cliquer sur **Démarrer**.

Rufus efface entièrement la clé sélectionnée. Ne choisis jamais ton SSD Windows ou un disque de données.

## 2. Démarrer sur la clé

1. Laisser la clé branchée.
2. Redémarrer le PC et ouvrir le menu de démarrage UEFI (souvent F8, F11, F12 ou Échap).
3. Sélectionner la clé USB.
4. Choisir **Démarrer FiveLab OS Live (session RAM)**.
5. Attendre le lancement du bureau KDE.

## 3. Utiliser et quitter la session

- Tu peux découvrir le bureau et tester le matériel détecté.
- Le système démarre depuis l'image compressée sur la clé.
- Les changements de la session sont temporaires et stockés dans une couche en RAM.
- À l'arrêt, les changements sont perdus : le contenu de tes SSD internes n'est pas modifié par cette édition Live.

## Important

- Cette image est une préversion basée sur Bazzite KDE NVIDIA Open, destinée notamment à la RTX 3060.
- Elle ne contient pas encore toute l'interface FiveLab finale.
- Elle n'installe pas automatiquement le système sur un SSD.
- FiveM n'est pas officiellement pris en charge sous Linux : garde Windows pour jouer.
