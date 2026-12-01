# Building and distributing the custom Proton

The compatibility wrapper and Proton payload are packaged together as one Steam-visible tool. Proton is a large third-party build and must be obtained or built under its own license.

The required Wine-side behavior is:

```text
DSVR_BYPASS_KEYED_MUTEX=1
```

When enabled, the patched `win32u` implementation skips the keyed-mutex acquire/release calls used by the DSVR/DXVK frame-copy path. The same source change must be built into both the x86_64 and 32-bit Wine libraries. The result must remain a complete Proton tree.

This repository pins Valve Proton `proton-11.0-3` and carries the source patches used by the known-good WiVRn setup. The build script produces a complete Steam compatibility-tool directory; it does not modify the installed game.

For maintainers, install the host prerequisites, then run:

```bash
sudo apt install build-essential git gcc-mingw-w64-x86-64
./scripts/build-proton.sh
```

The script clones Proton when needed, initializes its Wine submodule, applies the Proton and Wine patches, compiles the VR initialization helper, invokes Proton's official `make redist` target, and creates a single-entry `.tar.zst` archive plus SHA-256 checksum under `dist/`. The archive contains the `DSVR WiVRn` wrapper and its nested Proton payload and can be unpacked into Steam's `compatibilitytools.d/` directory.

GitHub Actions can run the same build from **Actions → Build custom Proton**. A tag named `v*` additionally publishes the archive and checksum as a GitHub Release. Proton is a large build and may take several hours on a hosted runner.

Until a release is published, use a compatible build supplied separately and run:

```bash
python3 tools/setup_linux.py check setup.json
```

The check will reject builds that do not contain the marker in both Wine architectures.
