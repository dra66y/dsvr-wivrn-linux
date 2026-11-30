# Troubleshooting

## Black headset image

Confirm that WiVRn is connected before launching. Then inspect:

```text
Dead Space/dsvr/dsvr.log
```

OpenXR should reach `FOCUSED`, and the DSVR copy counters should increase. If OpenXR reaches `FOCUSED` but copy counters remain zero, the selected Proton is probably missing the matched keyed-mutex workaround.

## Steam launches flat

Confirm that Steam has `DSVR WiVRn` selected as the compatibility tool and that WiVRn's standard launch options are present. Do not add a global OpenXR symlink as a first troubleshooting step.

## WiVRn runtime is not visible

The launch-options line must be WiVRn's standard command:

```bash
PRESSURE_VESSEL_IMPORT_OPENXR_1_RUNTIMES=1 PRESSURE_VESSEL_FILESYSTEMS_RW=/var/lib/flatpak/app/io.github.wivrn.wivrn %command%
```

The compatibility wrapper resolves the installed WiVRn files internally, so a Flatpak deployment-hash change does not require editing Steam launch options.
It also selects WiVRn's `openxr_wivrn.json` manifest inside the wrapper; do not add a deployment-specific `XR_RUNTIME_JSON` value to Steam's launch options.

## OpenXR starts but no headset is detected

Connect the Quest in WiVRn first. Steam may cache a failed runtime initialization for the current process; exit the game completely and relaunch after reconnecting.

## Recovery

```bash
python3 tools/setup_linux.py rollback setup.json
```

Rollback removes only the generated compatibility tool. It does not delete or overwrite the game, DSVR files, saves or global OpenXR configuration.
