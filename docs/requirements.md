# Requirements

## Game and mod

Install Dead Space (2008) through Steam and install DSVR 1.4 or a later version that has been tested with this project. The installer must leave the game files in the normal Steam library layout and must contain `Dead Space.exe`, `dsvr_core.dll` and `openxr_loader.dll`.

## WiVRn

Install the WiVRn desktop server and Quest client. Connect the headset before starting the game. The setup tool needs the WiVRn Flatpak `files` directory, which contains:

```text
share/openxr/1/openxr_wivrn.json
xrizer/
```

## Proton

Install the bundled Proton archive from the Releases page. It contains WineOpenXR and the DSVR keyed-mutex patch in one Steam-visible `DSVR WiVRn` compatibility tool. The tool checks the x86_64 and 32-bit Wine trees for the `DSVR_BYPASS_KEYED_MUTEX` marker.

## Steam runtime

Install Steam Linux Runtime 4 from Steam's Tools library. Steam supplies pressure-vessel. Use the standard launch options shown by the WiVRn dashboard; this project does not generate a deployment-specific Flatpak path.
