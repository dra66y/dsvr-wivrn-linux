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

For normal use, download the matching `dsvr-wivrn-*.tar.zst` archive from this repository's Releases page and extract it into Steam's `compatibilitytools.d` directory. The archive contains a single Steam-visible wrapper with the complete Proton tree nested below it. See [`proton-distribution.md`](proton-distribution.md). Maintainers can reproduce that archive with [`scripts/build-proton.sh`](../scripts/build-proton.sh); the pinned source and patches are described in [`build-proton.md`](build-proton.md).

## Tool layout

The bundled layout is:

```text
~/.local/share/Steam/compatibilitytools.d/DSVR-WiVRn/proton-dist/proton
```

The top-level `DSVR-WiVRn/proton` is the launcher shim, and `proton-dist` is the complete Proton directory. Steam selects only the top-level `DSVR-WiVRn` tool; users should not select the nested Proton separately.
