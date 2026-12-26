# DRH and the official game, side by side

What the site says of DRH's frame rate next to the official game's comes from
here. Both are played by hand through the same scenes (`scenes.json`), 30
seconds each, and a tool reads the time of every frame: MangoHud on Linux,
PresentMon on Windows. The official game runs through Proton on Linux.

For the two to compare:

- in both games, FPS on Unlimited and V-Sync off (they have the same options,
  60 FPS and V-Sync on by default in the official one), the same resolution and
  window mode, and the Quality preset;
- DRH without mods, the same hero and the same weapon, alone in the dungeon;
- nothing else running, a laptop plugged in, and no frame generation or
  post-processing layer: `setup` turns lsfg-vk and vkBasalt off for the
  official game, since lsfg-vk held it to the screen's 144 Hz here;
- two passes of each game, in turn, for the machine to be as warm for both.

## Linux

    python3 tools/versus/linux.py setup      # what to set, once
    python3 tools/versus/linux.py official   # then drh, official, drh

## Windows

Copy `windows.ps1` and `scenes.json` in a folder, and make an empty one for DRH
to start without mods: `--mods-dir C:\no-mods` in the launcher's Extra
arguments. From a PowerShell started as administrator, in the first folder:

    powershell -ExecutionPolicy Bypass -File windows.ps1 official
    powershell -ExecutionPolicy Bypass -File windows.ps1 drh

It downloads PresentMon once, and checks it. In a virtual machine without a
graphics card, PresentMon sees no frame.

## Results

Each pass leaves a file in `results/`. Bring them all here, then:

    python3 tools/versus/linux.py table
