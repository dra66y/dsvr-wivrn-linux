# Building the custom Proton

The compatibility wrapper is intentionally separate from Proton itself. Proton is a large third-party build and must be obtained or built under its own license.

The required Wine-side behavior is:

```text
DSVR_BYPASS_KEYED_MUTEX=1
```

When enabled, the patched `win32u` implementation skips the keyed-mutex acquire/release calls used by the DSVR/DXVK frame-copy path. The same source change must be built into both the x86_64 and 32-bit Wine libraries. The result must remain a complete Proton tree.

The first known-good build used a CachyOS Proton/WineOpenXR base and a full matched Wine rebuild. The exact upstream source revision and source-level patch still need to be pinned before this repository can provide a reproducible Proton build script. Until then, use a compatible build supplied separately and run:

```bash
python3 tools/setup_linux.py check setup.json
```

The check will reject builds that do not contain the marker in both Wine architectures.

