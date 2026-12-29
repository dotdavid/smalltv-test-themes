#!/usr/bin/env python3
"""Build the smalltv-mod test themes into packages/. See README.md.

    python3 build.py --stheme PATH/TO/stheme.py
    python3 build.py --stheme ... --url https://192.168.1.10:8443/v1/forecast   # your own test server

stheme.py has to know device.wifi (smalltv-mod PR #296). Needs Pillow for the Island Time copy.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import island_time_1_3_0 as island

ROOT = Path(__file__).resolve().parent
# Fixed coordinates (Greenwich), so no theme needs the location switch.
URL = ("https://api.open-meteo.com/v1/forecast?latitude=51.48&longitude=0"
       "&current=temperature_2m,weather_code,is_day,wind_speed_10m")
INTERVAL = 60   # seconds; short, so several fetches can be watched


def text(id_, x, y, value, size=16, color="#ffffff", **extra):
    return {"id": id_, "type": "text", "x": x, "y": y, "value": value, "size": size, "color": color, **extra}


def theme(id_, name, layers, url=None):
    t = {"spec": 2,
         "theme": {"id": id_, "name": name, "author": "dotdavid", "version": "1.0.0"},
         "display": {"width": 240, "height": 240, "background": "#000000"}}
    if url:
        source = {"id": "wx", "interval": INTERVAL, "url": url,
                  "fields": [{"id": "temp", "path": "current.temperature_2m", "decimals": 0}]}
        if url.startswith("https:"):
            source["insecureTls"] = True
        t["data"] = [source]
    t["layers"] = layers
    return t


def https_layers(label):
    return [text("clock", 40, 80, "{HH}:{MM}", 48),
            text("temp", 40, 150, "{wx.temp} C", 32),
            text("label", 40, 200, label, 16, "#808080")]


def https_tiny(url):
    return theme("test-https-tiny", "Test HTTPS tiny", https_layers("HTTPS tiny"), url)


def https_heavy(url):
    """No animation, but 36 long static texts, to leave less heap than Island Time does."""
    layers = https_layers("HTTPS heavy")
    for i in range(36):
        layers.append(text(f"t{i}", 4 + (i % 4) * 58, 4 + (i // 4) * 8,
                           f"static label number {i} " + "x" * 90, 8, "#303030"))
    return theme("test-https-heavy", "Test HTTPS heavy", layers, url)


def wifi():
    """No data source, so the heap readings are only about device.wifi."""
    def only_when(state, y):    # parked above the screen in the other state
        out = [y, -60] if state == 0 else [-60, y]
        return {"bind": {"y": {"source": "device.wifi", "input": [0, 1], "output": out}}}
    return theme("test-device-wifi", "Test device.wifi", [
        text("clock", 40, 30, "{HH}:{MM}:{SS}", 32),
        text("value", 40, 90, "device.wifi = {device.wifi}", 16),
        text("on", 40, -60, "WIFI ON", 32, "#40e060", **only_when(1, 130)),
        text("off", 40, -60, "WIFI OFF", 32, "#ff4040", **only_when(0, 180))])


def write(folder, manifest):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "theme.json").write_text(json.dumps(manifest, separators=(",", ":"), ensure_ascii=False))


def https_island(src, url):
    """Island Time 1.3.0 with its own id, fixed coordinates and a short interval; otherwise unchanged."""
    island.build(dest=src)
    folder = src / "island-time"
    t = json.loads((folder / "theme.json").read_text())
    t["theme"].update(id="test-https-island", name="Test HTTPS Island Time")
    d = t["data"][0]
    d.pop("location")
    d.update(url=url, interval=INTERVAL)
    write(folder, t)
    return folder


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stheme", required=True, help="path to smalltv-mod's stheme.py")
    ap.add_argument("--url", default=URL, help="data URL for the HTTPS themes")
    a = ap.parse_args()
    src, out = ROOT / "sources", ROOT / "packages"
    out.mkdir(exist_ok=True)
    folders = {"test-https-island": https_island(src, a.url)}
    for t in (https_tiny(a.url), https_heavy(a.url), wifi()):
        id_ = t["theme"]["id"]
        write(src / id_, t)
        folders[id_] = src / id_
    for id_, folder in folders.items():
        pkg = out / f"{id_}.stheme"
        for cmd in (["build", folder, pkg], ["validate", pkg]):
            subprocess.run([sys.executable, a.stheme, *map(str, cmd)], check=True)


if __name__ == "__main__":
    main()
