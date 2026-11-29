#include <windows.h>
#include <winreg.h>

typedef BOOL (__cdecl *init_registry_fn)(void);

int WINAPI WinMain(HINSTANCE instance, HINSTANCE previous, LPSTR command_line, int show)
{
    HMODULE module;
    init_registry_fn init;

    (void)instance;
    (void)previous;
    (void)command_line;
    (void)show;

    module = LoadLibraryA("vrclient_x64.dll");
    if (!module) return 10;
    init = (init_registry_fn)GetProcAddress(module, "vrclient_init_registry");
    if (!init) return 11;
    if (!init()) return 12;

    for (int i = 0; i < 30; ++i) {
        HKEY key;
        DWORD state, type = 0, size = sizeof(state);
        if (RegOpenKeyExA(HKEY_CURRENT_USER, "Software\\Wine\\VR", 0,
                          KEY_READ, &key) == ERROR_SUCCESS) {
            if (RegQueryValueExA(key, "state", NULL, &type,
                                 (BYTE *)&state, &size) == ERROR_SUCCESS) {
                RegCloseKey(key);
                if (type == REG_DWORD && state == 1) return 0;
                if (type == REG_DWORD && state == (DWORD)-1) return 13;
            } else {
                RegCloseKey(key);
            }
        }
        Sleep(1000);
    }
    return 14;
}
