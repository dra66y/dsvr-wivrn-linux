# Troubleshooting

## Black headset image

Confirm that WiVRn is connected before launching. Then inspect:

```text
Dead Space/dsvr/dsvr.log
```

OpenXR should reach `FOCUSED`, and the DSVR copy counters should increase. If OpenXR reaches `FOCUSED` but copy counters remain zero, the selected Proton is probably missing the matched keyed-mutex workaround.

## Steam launches flat

Confirm that Steam has `DSVR WiVRn` selected as the compatibility tool and that the generated launch options are present. Do not add a global OpenXR symlink as a first troubleshooting step.

## WiVRn runtime is not visible

The launch-options line must contain both `PRESSURE_VESSEL_IMPORT_OPENXR_1_RUNTIMES=1` and `PRESSURE_VESSEL_FILESYSTEMS_RW=...`. Re-run `install` if the WiVRn path changed after a Flatpak update.

## OpenXR starts but no headset is detected

Connect the Quest in WiVRn first. Steam may cache a failed runtime initialization for the current process; exit the game completely and relaunch after reconnecting.

## Recovery

```bash
python3 tools/setup_linux.py rollback setup.json
```

Rollback removes only the generated compatibility tool. It does not delete or overwrite the game, DSVR files, saves or global OpenXR configuration.
