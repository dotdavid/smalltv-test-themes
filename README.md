# SmallTV test themes

Small themes for testing [smalltv-mod](https://github.com/giovi321/smalltv-mod) changes on a device.
They are not meant as everyday clocks. The installable files are in [`packages/`](packages/).

## HTTPS data ([#264](https://github.com/giovi321/smalltv-mod/issues/264), PR [#274](https://github.com/giovi321/smalltv-mod/pull/274))

Each theme fetches Open-Meteo over `https://` every 60 seconds, for fixed coordinates (Greenwich), so the location
switch is not needed. The results are from one `c2-sdc2` board, on 24 and 29 December 2026. "Free heap" is with the
theme showing and no fetch running.

| Package | What it is | Free heap | First #274 build (LAN server) | Second #274 build, `e41dd66` (Open-Meteo) |
|---|---|---|---|---|
| `test-https-tiny` | Three texts | about 61 KB | Often `ok`, sometimes ran into the 10 s limit | `failed` every time, and one restart |
| `test-https-island` | Island Time 1.3.0, animated | about 51 KB | Restart within seconds of the first fetch | `refused`, 4 of 4 |
| `test-https-heavy` | 39 texts, no animation | about 45 KB | `failed` at once | `refused`, 4 of 4 |

The second build refuses an HTTPS fetch that starts with less than 58,000 B free. After a crash the board starts in safe
mode, which draws and fetches nothing, so restart it before the next run. Read `fetchLast`, `fetchRefused`, `heap`, `uptime` and `reset` in `/api/status`.

## `device.wifi` (PR [#296](https://github.com/giovi321/smalltv-mod/pull/296))

`test-device-wifi` shows the time with seconds, the value of `device.wifi`, and either WIFI ON (green) or WIFI OFF
(red). It fetches nothing. Firmware without #296 refuses to install it, so it is separate from the HTTPS themes.

1. Note the free heap on the System page.
2. Turn the access point off. WIFI OFF should replace WIFI ON within a second or two of the link dropping, while the
   seconds keep counting.
3. Turn it on again. WIFI ON should return once the TV has reconnected. Note the free heap again.

## Building

Needs Python 3, Pillow and a `stheme.py` that knows `device.wifi` (from #296):

```sh
python3 build.py --stheme path/to/stheme.py
python3 build.py --stheme path/to/stheme.py --url https://192.168.1.10:8443/v1/forecast   # your own test server
```

`island_time_1_3_0.py` is `make_theme.py` from [Island Time](https://github.com/dotdavid/smalltv-islandtime) v1.3.0,
unchanged. Only the theme ID, name, data URL and interval differ in the test copy, and it does not ask for the location.
