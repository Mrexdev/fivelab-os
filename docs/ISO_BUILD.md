# Construire l'ISO FiveLab OS

## Ce que fait le workflow

Le workflow GitHub Actions `.github/workflows/build-iso.yml` construit une image personnalisée à partir de `ghcr.io/ublue-os/bazzite-nvidia-open:stable`, puis demande à `bootc-image-builder` de produire un ISO Anaconda. L'artefact et son fichier SHA-256 sont conservés 14 jours dans GitHub Actions.

## Préparer le dépôt GitHub

1. Créer un dépôt GitHub nommé `fivelab-os`.
2. Envoyer le contenu de cette archive à la racine du dépôt (le dossier `.github` doit être à la racine).
3. Dans GitHub, ouvrir **Actions** et autoriser les workflows si GitHub le demande.
4. Ouvrir **Actions → Build FiveLab OS ISO → Run workflow**.
5. Cocher la confirmation et lancer la compilation.
6. Quand le workflow est terminé avec succès, ouvrir son exécution puis télécharger l'artefact `FiveLab-OS-ISO-*`.

Aucun secret GitHub ni clé de signature n'est requis pour cette première compilation personnelle. Avant une distribution publique, ajouter la signature Cosign, une politique de publication et une vérification de provenance.

## Limites de cette première ISO

- Cette version est une image Bazzite KDE NVIDIA personnalisée avec les premiers fichiers FiveLab et le diagnostic matériel en lecture seule.
- Elle n'intègre pas encore le bureau Qt/QML complet, le thème Plasma définitif, le Game Installer final ou un client FiveM Linux fonctionnel.
- Le client FiveM n'est pas officiellement pris en charge sous Linux par Cfx.re. Garder Windows pour FiveM jusqu'à validation d'une méthode prise en charge.
- La génération de l'ISO se fait sur GitHub Actions : elle ne peut pas être exécutée dans cet environnement de conversation sans accès au dépôt GitHub de l'utilisateur.

## Sécurité avant installation

L'installateur peut effacer le disque choisi. Sauvegarder les données et identifier précisément le SSD cible par son modèle et sa capacité. Pour protéger Windows, la méthode la plus sûre est d'éteindre le PC et de déconnecter physiquement son SSD pendant l'installation de FiveLab OS sur le SSD secondaire. Ne jamais lancer l'installation tant que le disque cible n'est pas identifié sans ambiguïté.

## Dépannage

Si la compilation échoue, ouvrir l'exécution GitHub Actions, copier le premier message d'erreur complet du job et le joindre au chat pour correction. Ne pas télécharger ou flasher un artefact issu d'un workflow en échec.
