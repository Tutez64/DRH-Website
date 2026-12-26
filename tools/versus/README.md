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
    python3 tools/versus/linux.py official   # then drh V21, official, drh V21

## Windows

Copy `windows.ps1` and `scenes.json` in a folder, and make an empty one for DRH
to start without mods: `--mods-dir C:\no-mods` in the launcher's Extra
arguments. From a PowerShell started as administrator, in the first folder:

    powershell -ExecutionPolicy Bypass -File windows.ps1 official
    powershell -ExecutionPolicy Bypass -File windows.ps1 drh V21

It downloads PresentMon once, and checks it. In a virtual machine without a
graphics card, PresentMon sees no frame.

## Results

`desktop` is a Ryzen 7 3700X with a Radeon RX 6600 XT, `laptop` a Ryzen 7 5700U
with its integrated graphics, at 1920x1080. `desktop, busy` is a first pass with other programs open, which took 14 GB of
memory more and about 10% of the processor. The official game hardly felt it,
DRH lost up to a third of its frame rate: close everything first.

The mean can hide an uneven game: in the town, the official one draws frames of
2 ms with one of 16 to 25 ms 24 times a second, at the pace of its animations.
The 1% low, the rate that 99% of the frames keep to, shows it.

Each pass leaves a file in `results/`. Bring them all here, then:

    python3 tools/versus/linux.py table
