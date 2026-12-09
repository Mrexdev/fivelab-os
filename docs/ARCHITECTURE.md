# Architecture — première itération

## Décision de plateforme

Use the Bazzite **Desktop** image (KDE Plasma) for the first PC edition. Do not start from the handheld/deck image: this product is intended for a keyboard-and-mouse desktop. The exact base image must be chosen from the official Bazzite picker after confirming the PC's GPU and generation.

## Layering strategy

1. Keep Bazzite's atomic image and rollback model.
2. Derive a FiveLab image using the official Universal Blue image template.
3. Ship FiveLab branding, defaults, desktop configuration and the Hub app in the derived image.
4. Keep user applications and games in supported app formats (primarily Flatpak) rather than baking game payloads into the OS image.
5. Keep FiveM status explicit: Cfx.re's official FAQ says the FiveM client cannot run on Linux. Do not show a false "ready" status. Reassess only after upstream support changes or verified compatibility testing.

## Milestones

### M0 — product foundation
- Confirm target PC hardware and backup/recovery plan.
- Confirm target GPU image and Secure Boot requirements.
- Set up Git repository and CI secrets/signing.

### M1 — desktop prototype
- Run FiveLab Hub as a normal KDE application.
- Replace static prototype actions with real app discovery and installation flows.
- Add actual GPU telemetry and drive selection.

### M2 — desktop integration
- Theme KDE Plasma, SDDM login, icons, cursor, wallpaper, panel and dock.
- Configure autostart and keyboard shortcuts.
- Validate accessibility, multiple displays, fractional scaling and Wayland.

### M3 — derived Bazzite image
- Build from the official image template.
- Publish signed test images to a private GitHub Container Registry package.
- Test update, rollback and recovery paths.

### M4 — installer and release
- Produce a bootable installer using the supported Bazzite/Universal Blue flow.
- Verify checksums and test installation on spare hardware.
- Publish hardware support matrix and recovery instructions.
