# Updating DSVR

DSVR updates replace game-side files. The Proton/WiVRn wrapper is separate and normally remains installed.

After installing a new DSVR version:

```bash
python3 tools/setup_linux.py check setup.json
python3 tools/setup_linux.py install setup.json
```

If the new release changes its renderer or OpenXR path, the keyed-mutex workaround may need revision. Check `dsvr/dsvr.log` for:

```text
XR: runtime WiVRn
headset Meta Quest 3
Session ... FOCUSED
XR_COPY ... > 0
DXVK ... copies > 0
```

Do not assume that a new DSVR release is compatible without testing both eyes and head tracking.

