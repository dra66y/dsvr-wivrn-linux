#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
work_root="${DSVR_PROTON_WORK_ROOT:-${repo_root}/.proton-build}"
proton_dir="${work_root}/proton"
build_name="${DSVR_PROTON_BUILD_NAME:-DSVR-WiVRn-Proton-11.0-3}"
proton_ref="${DSVR_PROTON_REF:-proton-11.0-3}"
archive_name="dsvr-wivrn-${proton_ref#proton-}.tar.zst"

mkdir -p "$work_root" "$repo_root/dist"

if [[ ! -d "$proton_dir/.git" ]]; then
  git clone --branch "$proton_ref" --depth 1 --recurse-submodules \
    https://github.com/ValveSoftware/Proton.git "$proton_dir"
else
  git -C "$proton_dir" fetch --depth 1 origin "$proton_ref"
  git -C "$proton_dir" checkout --detach FETCH_HEAD
  git -C "$proton_dir" submodule update --init --recursive
fi

if ! git -C "$proton_dir" diff --quiet || ! git -C "$proton_dir" diff --cached --quiet; then
  echo "Proton checkout has local changes; refusing to apply patches twice." >&2
  exit 1
fi

git -C "$proton_dir" apply "$repo_root/patches/proton/0001-run-dsvr-vr-init-helper.patch"
git -C "$proton_dir/wine" apply "$repo_root/patches/wine/0001-win32u-dsvr-keyed-mutex-bypass.patch"

if ! command -v x86_64-w64-mingw32-gcc >/dev/null; then
  echo "Missing x86_64-w64-mingw32-gcc; install the MinGW-w64 cross compiler." >&2
  exit 1
fi

helper_tmp="${work_root}/vr-init-helper.exe"
x86_64-w64-mingw32-gcc -Os -s -mwindows -o "$helper_tmp" "$repo_root/src/vr-init-helper.c" \
  -ladvapi32

if [[ ! -x "$proton_dir/configure.sh" ]]; then
  chmod +x "$proton_dir/configure.sh"
fi
configure_dir="${work_root}/configure-${build_name}"
mkdir -p "$configure_dir"
cd "$configure_dir"
"$proton_dir/configure.sh" --build-name "$build_name" --container-engine docker --enable-ccache
build_dir="${configure_dir}/build/build-${build_name}"
make -C "$configure_dir" redist

redist_dir="${configure_dir}/redist"
if [[ ! -d "$redist_dir/files" ]]; then
  echo "Proton redist output was not found at $redist_dir" >&2
  exit 1
fi
install -D -m 0755 "$helper_tmp" "$redist_dir/files/bin/vr-init-helper.exe"

tool_dir="${repo_root}/dist/DSVR-WiVRn"
rm -rf "$tool_dir"
mkdir -p "${repo_root}/dist"
mkdir -p "$tool_dir/proton-dist"
cp -a "$redist_dir"/. "$tool_dir/proton-dist/"
for metadata in compatibilitytool.vdf toolmanifest.vdf version; do
  cp -a "$repo_root/tools/compatibility-tool/$metadata" "$tool_dir/$metadata"
done
cp -a "$repo_root/tools/compatibility-tool/proton" "$tool_dir/proton"
cp -a "$repo_root/tools/dsvr-wivrn-launch" "$tool_dir/dsvr-wivrn-launch"
rm -f "$tool_dir/dsvr-wivrn.env" "$tool_dir/openvrpaths.vrpath"
tar --zstd -cf "${repo_root}/dist/${archive_name}" -C "${repo_root}/dist" DSVR-WiVRn
(cd "${repo_root}/dist" && sha256sum "$archive_name" > "$archive_name.sha256")
echo "Created ${repo_root}/dist/${archive_name}"
