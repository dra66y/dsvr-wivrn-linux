# DSVR WiVRn Linux

Run the Dead Space (2008) DSVR mod through Proton and stream it to a Quest headset with WiVRn.

This project packages the Linux-side setup that was validated with DSVR 1.4, Steam Proton, WineOpenXR and WiVRn. It installs a private Steam compatibility-tool wrapper and uses WiVRn's standard Steam launch options. It does **not** replace the DSVR installer, Steam, Proton, WiVRn or the game.

## Status

The known-good path is:

```text
Steam -> pressure-vessel -> complete custom Proton/Wine build
     -> WineOpenXR -> WiVRn -> Quest 3
     -> DSVR's Vulkan frame-copy path
```

The custom Proton must be a complete matching build containing the WineOpenXR support and the DSVR keyed-mutex workaround in both 64-bit and 32-bit Wine. The preflight checks for the patch marker in both `win32u.so` files. Do not copy a single `win32u.so` from one Proton into another.

## Requirements

- Linux with Steam and Steam Linux Runtime 4 installed.
- Dead Space (2008) installed through Steam, AppID `17470`.
- A working DSVR installation. Install DSVR from its own distribution; this project does not redistribute it.
- WiVRn desktop server and Quest client connected before launch.
- The released complete Proton build. See [`docs/proton.md`](docs/proton.md) and [`docs/proton-distribution.md`](docs/proton-distribution.md).
- Python 3.10+ and Git.

## Install

### 1. Install the bundled compatibility tool

Download the [unified DSVR WiVRn release](https://github.com/dra66y/dsvr-wivrn-linux/releases/tag/dsvr-wivrn-11.0-3), verify its checksum, and extract it into Steam's compatibility-tools directory:

```bash
mkdir -p ~/.local/share/Steam/compatibilitytools.d
tar --zstd -xf dsvr-wivrn-11.0-3.tar.zst \
  -C ~/.local/share/Steam/compatibilitytools.d
```

The archive installs the `DSVR WiVRn` compatibility tool. Its Proton build is bundled inside the tool:

```text
~/.local/share/Steam/compatibilitytools.d/DSVR-WiVRn/
├── proton                 # DSVR WiVRn launcher used by Steam
└── proton-dist/           # bundled patched Proton engine
```

Restart Steam after extracting the archive. Maintainers who need to build the archive can use [`scripts/build-proton.sh`](scripts/build-proton.sh); see [`docs/build-proton.md`](docs/build-proton.md).

### 2. Clone this repository and configure the installer

```bash
git clone https://github.com/dra66y/dsvr-wivrn-linux.git
cd dsvr-wivrn-linux
cp setup.example.json setup.json
${EDITOR:-nano} setup.json
```

Leave `base_proton` empty when using the release archive. The installer detects the Proton executable bundled inside `DSVR-WiVRn` automatically. Set this field only when supplying a separate compatible Proton build instead.

### 3. Run the preflight and installer

```bash
python3 tools/setup_linux.py check setup.json
python3 tools/setup_linux.py install setup.json
```

If DSVR is not installed yet, follow [`docs/dsvr-installation.md`](docs/dsvr-installation.md). The official Dead Space VR mod page is [talemann-vr.com/DeadSpace](https://talemann-vr.com/DeadSpace/index.html).

The installer validates and refreshes the local `DSVR WiVRn` tool. It does not change Steam's per-game compatibility setting or create/modify global OpenXR symlinks.

In Steam, select **DSVR WiVRn** as Dead Space's compatibility tool. Use the standard launch-options line shown by the WiVRn dashboard:

```bash
PRESSURE_VESSEL_IMPORT_OPENXR_1_RUNTIMES=1 PRESSURE_VESSEL_FILESYSTEMS_RW=/var/lib/flatpak/app/io.github.wivrn.wivrn %command%
```

Paste it into Dead Space's Steam launch options and press Play.

Connect WiVRn before launching. The first successful run should show `WiVRn`, a Quest headset, an OpenXR session in `FOCUSED`, and non-zero DSVR frame-copy counters in `dsvr/dsvr.log`.

## Update and rollback

After updating DSVR, run:

```bash
python3 tools/setup_linux.py check setup.json
python3 tools/setup_linux.py install setup.json
```

Backups made by this tool are stored under `linux-fixes/backups/`. To remove the generated compatibility tool and restore the previous DSVR executable when available:

```bash
python3 tools/setup_linux.py rollback setup.json
```

See [`docs/updating.md`](docs/updating.md) and [`docs/troubleshooting.md`](docs/troubleshooting.md).

## Legal and distribution notes

This repository contains scripts, configuration templates and documentation only. Do not commit Dead Space files, DSVR binaries, WiVRn runtime files, Steam runtime files or a Proton archive unless you have the right to redistribute them. Users must obtain those components from their respective sources.
