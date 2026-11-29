# Proton requirements

The tested setup uses a complete custom Proton/Wine build with:

1. WineOpenXR support that can reach WiVRn through pressure-vessel.
2. Matching x86_64 and i386 Wine libraries.
3. A `win32u` keyed-mutex workaround for DSVR's Vulkan frame-copy path.
4. The WoW64 path enabled for the 32-bit Dead Space executable.

The workaround is enabled at runtime with:

```bash
DSVR_BYPASS_KEYED_MUTEX=1
```

This is not equivalent to copying one DLL into an unrelated Proton build. Keep the entire build together. The wrapper validates that the configured Proton contains a `proton` launcher, `files/`, and both Wine architecture directories.

The public repository intentionally does not redistribute a Proton archive. Use a build you are legally permitted to obtain, or build one from a compatible Proton/Wine source tree using the documented DSVR patch. A future release will add a reproducible build recipe once the exact upstream source revision and source-level patch are pinned.

## Tool layout

The configured path should point to the Proton executable, for example:

```text
~/.local/share/Steam/compatibilitytools.d/proton-cachyos-wineopenxr-fix/proton
```

It must remain a complete Proton directory. Do not point it at only `files/` or at a DLL.

