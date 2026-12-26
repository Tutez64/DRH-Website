#!/usr/bin/env python3
"""Measures the frame rate of DRH and of the official game in the same few
scenes, on Linux, with MangoHud. See README.md.

    python3 tools/versus/linux.py setup           what to set, once
    python3 tools/versus/linux.py drh             a pass, the game being open
    python3 tools/versus/linux.py official
    python3 tools/versus/linux.py table           what was measured, everywhere
"""
import csv
import json
import platform
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
WORK = Path.home() / ".cache" / "drh-versus"
SECONDS = 30
SCENES = json.loads((HERE / "scenes.json").read_text())
GAMES = ("official", "drh")


def stats(times):
    """The mean frame rate, and the one 99% of the frames keep to."""
    slow = sorted(times)[min(len(times) - 1, int(len(times) * 0.99))]
    return {"fps": round(1000 * len(times) / sum(times), 1), "low": round(1000 / slow, 1), "seconds": round(sum(times) / 1000, 1)}


def capped(times):
    """The rate the frames keep to when something holds them to it."""
    mean = 1000 * len(times) / sum(times)
    close = sum(abs(t - 1000 / mean) < 0.04 * 1000 / mean for t in times) / len(times)
    rate = min((24, 30, 48, 60, 72, 75, 90, 120, 144, 165, 180, 240), key=lambda r: abs(r - mean))
    return rate if close > 0.8 and abs(rate - mean) < 0.015 * rate else None


def frame_times(log):
    lines = log.read_text().splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("fps,"))
    return [float(row["frametime"]) for row in csv.DictReader(lines[start:]) if float(row["frametime"]) > 0]


def setup():
    empty = WORK / "no-mods"
    empty.mkdir(parents=True, exist_ok=True)
    conf = WORK / "MangoHud.conf"
    conf.write_text(f"output_folder={WORK}\nlog_duration={SECONDS}\nlog_interval=0\ntoggle_logging=Shift_L+F2\nfps\nframetime=0\nposition=top-right\n")
    print(f"""In both games, in Settings > Display and Graphics:
  FPS Unlimited, V-Sync off, the same resolution and window mode, Quality.

Official game, in Steam > Properties > Launch options:
  MANGOHUD=1 MANGOHUD_CONFIGFILE={conf} DISABLE_LSFG=1 DISABLE_VKBASALT=1 %command%

DRH, in DRH Launcher > Options > Pre-launch command:
  MANGOHUD_CONFIGFILE={conf} mangohud --dlsym
and in Extra arguments, for it to start without your mods, which stay as they are:
  --mods-dir {empty}

Take all of it out once done.""")


def measure(game):
    if not (WORK / "MangoHud.conf").is_file():
        sys.exit("Run it with `setup` first.")
    kept = []
    for scene in SCENES:
        print(f"\n{scene['name']}: {scene['do']}")
        print(f"  Then left Shift + F2 in the game, and carry on for {SECONDS} seconds.", flush=True)
        known = set(WORK.glob("*.csv"))
        while True:
            time.sleep(0.5)
            done = [log for log in WORK.glob("*_summary.csv") if log not in known]
            if done:
                break
        log = done[0].with_name(done[0].name.replace("_summary.csv", ".csv"))
        times = frame_times(log)
        found = stats(times)
        print(f"  {found['fps']} FPS, 1% low {found['low']}")
        if found["seconds"] < SECONDS * 0.8:
            print(f"  Only {found['seconds']} seconds: it is left out, start this pass again.")
            continue
        if rate := capped(times):
            print(f"  Held to {rate}? Check that FPS is Unlimited and V-Sync off.")
            found["capped"] = rate
        kept.append({"scene": scene["id"], **found})
    machine = input("\nThis computer, in a few words (desktop, laptop...): ").strip() or platform.node()
    system = input("System (Linux): ").strip() or "Linux"
    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / f"{time.strftime('%Y%m%d-%H%M%S')}-{game}.json"
    out.write_text(json.dumps({"machine": machine, "system": system, "game": game, "scenes": kept}, indent=1) + "\n")
    print(f"Kept in {out}")


def table():
    rows = {}
    for file in sorted(RESULTS.glob("*.json")):
        run = json.loads(file.read_text(encoding="utf-8-sig"))
        for scene in run["scenes"]:
            key = (run["machine"], run["system"], scene["scene"])
            rows.setdefault(key, {}).setdefault(run["game"], []).append(scene)
    mean = lambda runs, what: sum(run[what] for run in runs) / len(runs)
    print(f"{'machine':14}{'system':10}{'scene':10}{'official':>16}{'DRH':>16}{'times':>8}")
    for (machine, system, scene), games in sorted(rows.items()):
        cells = [f"{mean(games[g], 'fps'):.0f} ({mean(games[g], 'low'):.0f}) x{len(games[g])}" if g in games else "-" for g in GAMES]
        ratio = f"{mean(games['drh'], 'fps') / mean(games['official'], 'fps'):.1f}x" if len(games) == 2 else ""
        held = " held to a rate" if any("capped" in run for runs in games.values() for run in runs) else ""
        print(f"{machine:14}{system:10}{scene:10}{cells[0]:>16}{cells[1]:>16}{ratio:>8}{held}")
    print("\nMean FPS (1% low) x passes")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) == 2 else ""
    if command == "setup":
        setup()
    elif command == "table":
        table()
    elif command in GAMES:
        measure(command)
    else:
        sys.exit(__doc__)
