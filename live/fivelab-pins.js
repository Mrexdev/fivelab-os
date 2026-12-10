// FiveLab OS default KDE panel favourites.
const allPanels = panels();
for (let i = 0; i < allPanels.length; ++i) {
    const widgets = allPanels[i].widgets();
    for (let j = 0; j < widgets.length; ++j) {
        const widget = widgets[j];
        if (widget.type === "org.kde.plasma.icontasks") {
            widget.currentConfigGroup = ["General"];
            widget.writeConfig("launchers", [
                "applications:fivelab-hub.desktop",
                "preferred://browser",
                "preferred://filemanager",
                "applications:org.kde.konsole.desktop"
            ]);
            widget.reloadConfig();
        }
    }
}
