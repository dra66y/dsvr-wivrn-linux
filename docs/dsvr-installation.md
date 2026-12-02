# Installing DSVR under Wine/Proton

Download the Dead Space VR mod from the [official Talemann Dead Space VR page](https://talemann-vr.com/DeadSpace/index.html). Do not download or redistribute the installer from this repository.

The official installer is a Windows executable. It can be run with Wine or with the same Proton prefix used by Steam. The installer normally installs the mod files and then runs a Windows PowerShell patch stage against `Dead Space.exe`.

## Option A: use a separate Wine prefix

This is the simplest way to run the installer. When the installer asks for the game directory, browse to it through Wine's `Z:` drive.

```bash
export DSVR_PREFIX="$HOME/.local/share/wineprefixes/dead-space-dsvr"
mkdir -p "$DSVR_PREFIX"
WINEPREFIX="$DSVR_PREFIX" winecfg
WINEPREFIX="$DSVR_PREFIX" wine "$HOME/Downloads/DSVR_1.4_Setup.exe"
```

Choose the real Steam game directory, for example:

```text
Z:\home\your-user\.local\share\Steam\steamapps\common\Dead Space
```

The prefix used for the installer does not need to be the prefix used to launch the game, because DSVR installs its files into the selected game directory. The final game launch still uses the Steam Proton prefix.

## Option B: run the installer in the Steam Proton prefix

This is useful when the installer needs to see the same Windows environment as the game. Close the game first and replace the paths below with your own:

```bash
export STEAM_ROOT="$HOME/.local/share/Steam"
export GAME_PREFIX="$HOME/.local/share/Steam/steamapps/compatdata/17470"
export DSVR_PROTON="$HOME/.local/share/Steam/compatibilitytools.d/DSVR-WiVRn/proton-dist/proton"
export STEAM_COMPAT_CLIENT_INSTALL_PATH="$STEAM_ROOT"
export STEAM_COMPAT_DATA_PATH="$GAME_PREFIX"

"$DSVR_PROTON" run \
  "Z:\\home\\user\\Downloads\\DSVR_1.4_Setup.exe"
```

If the installer does not recognize the game automatically, select it manually using its `Z:` path. Do not point the installer at the Proton prefix; point it at the directory containing `Dead Space.exe`.

## Run the bundled patch stage manually

The installer places the patcher in:

```text
Dead Space/dsvr/patcher/
```

The Windows entry point is `patch_exe.bat`. Run it through the same Wine/Proton environment after the installer finishes:

```bash
export GAME_DIR="$HOME/.local/share/Steam/steamapps/common/Dead Space"
export GAME_PREFIX="$HOME/.local/share/Steam/steamapps/compatdata/17470"
export DSVR_PROTON="$HOME/.local/share/Steam/compatibilitytools.d/DSVR-WiVRn/proton-dist/proton"
export STEAM_COMPAT_DATA_PATH="$GAME_PREFIX"
export STEAM_COMPAT_CLIENT_INSTALL_PATH="$HOME/.local/share/Steam"

"$DSVR_PROTON" run cmd.exe /c \
  "Z:${GAME_DIR}/dsvr/patcher/patch_exe.bat"
```

Because `cmd.exe` needs a Windows path, the most reliable form is to write the full path explicitly. For example:

```bash
"$DSVR_PROTON" run cmd.exe /c \
  'Z:\home\your-user\.local\share\Steam\steamapps\common\Dead Space\dsvr\patcher\patch_exe.bat'
```

The batch file calls:

```text
powershell -NoProfile -ExecutionPolicy Bypass -File dsvr_exe_patch.ps1
```

The PowerShell script performs two operations:

1. Removes the SteamStub using the bundled `steamless/Steamless.CLI.exe` when the executable contains the `.bind` section.
2. Sets the Windows `IMAGE_FILE_LARGE_ADDRESS_AWARE` flag so the game can use a 4-GB address space.

It saves the first original executable as:

```text
Dead Space.exe.dsvr_orig
```

Do not delete that backup.

## If the PowerShell stage does not run

This is the failure mode that motivated the Linux instructions. The DSVR files may be installed correctly while the final Windows patch step silently fails under Proton/Wine. Run the batch file manually and capture its output:

```bash
WINEDEBUG=+process,+loaddll \
  "$DSVR_PROTON" run cmd.exe /c \
  'Z:\home\your-user\.local\share\Steam\steamapps\common\Dead Space\dsvr\patcher\patch_exe.bat' \
  2>&1 | tee dsvr-patcher.log
```

If the batch file cannot start PowerShell, run the script directly through a Wine installation that provides Windows PowerShell:

```bash
WINEPREFIX="$DSVR_PREFIX" wine powershell.exe \
  -NoProfile -ExecutionPolicy Bypass \
  -File 'Z:\home\your-user\.local\share\Steam\steamapps\common\Dead Space\dsvr\patcher\dsvr_exe_patch.ps1' \
  -GameDir 'Z:\home\your-user\.local\share\Steam\steamapps\common\Dead Space'
```

The patch is successful when the script reports that `Dead Space.exe` is patched with 4-GB support and without SteamStub. The DSVR log should then report `GAME_BUILD: 4 GB address space yes` on the next launch.

## Undo the executable patch

The bundled script can restore the original backup:

```bash
"$DSVR_PROTON" run powershell.exe \
  -NoProfile -ExecutionPolicy Bypass \
  -File 'Z:\home\your-user\.local\share\Steam\steamapps\common\Dead Space\dsvr\patcher\dsvr_exe_patch.ps1' \
  -GameDir 'Z:\home\your-user\.local\share\Steam\steamapps\common\Dead Space' \
  -Undo
```

After the DSVR installer and executable patch both succeed, continue with the main Linux setup instructions.
