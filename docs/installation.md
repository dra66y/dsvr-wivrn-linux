# Installation

## 1. Install prerequisites

Install Steam, Steam Linux Runtime 4, WiVRn and the DSVR mod using their own distribution channels. Confirm that WiVRn connects to the Quest before configuring DSVR.

## 2. Configure paths

Copy the example configuration:

```bash
cp setup.example.json setup.json
```

Set:

- `steam_root`: the main Steam installation directory; this is where `compatibilitytools.d` is installed.
- `steam_library`: the Steam library containing Dead Space. It may be a secondary library.
- `dead_space_install`: the directory containing `Dead Space.exe`. Leave it empty to let the tool search Steam libraries.
- `wivrn_root`: the WiVRn Flatpak `files` directory, normally under `/var/lib/flatpak/app/io.github.wivrn.wivrn/.../files`.
- `base_proton`: optional when the bundled DSVR archive is already installed; otherwise the complete Proton executable, not just its `files` directory.

## 3. Run the read-only check

```bash
python3 tools/setup_linux.py check setup.json
```

Fix every reported error before continuing. `check` does not change the game, Steam configuration or Proton installation.

## 4. Install the wrapper

```bash
python3 tools/setup_linux.py install setup.json
```

This creates one compatibility tool named `DSVR-WiVRn`. The Proton payload is copied inside that tool when `base_proton` is supplied; the original Proton build is not modified.

## 5. Configure Steam

Select `DSVR WiVRn` in Dead Space's Compatibility settings. Copy the standard launch-options line shown by the WiVRn dashboard:

```bash
PRESSURE_VESSEL_IMPORT_OPENXR_1_RUNTIMES=1 PRESSURE_VESSEL_FILESYSTEMS_RW=/var/lib/flatpak/app/io.github.wivrn.wivrn %command%
```

Paste it into Dead Space's Launch Options. Connect the Quest in WiVRn, then launch Dead Space.
