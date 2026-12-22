/* Regression test for paths.h: VISE at a drive root (S:\plugins\phone-kit.asi) must give the web
 * host "S:\", which Windows' own command-line parser has to read back unchanged. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <shellapi.h>
#include <stdio.h>

#include "../src/paths.h"

static int failures;

static void expect_str(const wchar_t *what, const wchar_t *got, const wchar_t *want)
{
    if (wcscmp(got, want) != 0) {
        wprintf(L"FAIL %ls: got \"%ls\", want \"%ls\"\n", what, got, want);
        failures++;
    }
}

/* Splits the module path, builds the host command line, parses it the way the host's runtime does
 * (CommandLineToArgvW) and checks the folder that arrives after --vise. */
static void check(const wchar_t *module, const wchar_t *want_plugins, const wchar_t *want_vise,
                  const wchar_t *want_log)
{
    wchar_t plugins[MAX_PATH], vise[MAX_PATH], cmd[3 * MAX_PATH + 64], log[MAX_PATH];
    wchar_t **argv;
    int argc;
    if (!split_dirs(module, plugins, vise, MAX_PATH)) {
        wprintf(L"FAIL split_dirs(%ls) returned 0\n", module);
        failures++;
        return;
    }
    expect_str(L"plugins folder", plugins, want_plugins);
    expect_str(L"VISE folder", vise, want_vise);
    if (!join_path(log, MAX_PATH, vise, L"phone_kit_host.log")) {
        wprintf(L"FAIL join_path(%ls)\n", vise);
        failures++;
        return;
    }
    expect_str(L"log path", log, want_log);
    if (!host_command_line(cmd, sizeof cmd / sizeof cmd[0], L"C:\\host.exe", vise, 42)) {
        wprintf(L"FAIL host_command_line(%ls)\n", vise);
        failures++;
        return;
    }
    argv = CommandLineToArgvW(cmd, &argc);
    if (!argv || argc != 5) {
        wprintf(L"FAIL %ls parsed into %d arguments\n", cmd, argv ? argc : -1);
        failures++;
    } else {
        expect_str(L"--vise argument", argv[2], want_vise);
        expect_str(L"--pid argument", argv[4], L"42");
    }
    LocalFree(argv);
}

int main(void)
{
    wchar_t out[8];
    check(L"S:\\plugins\\phone-kit.asi", L"S:\\plugins", L"S:\\", L"S:\\phone_kit_host.log");
    check(L"C:\\Games\\VODKA\\plugins\\phone-kit.asi", L"C:\\Games\\VODKA\\plugins", L"C:\\Games\\VODKA",
          L"C:\\Games\\VODKA\\phone_kit_host.log");
    check(L"Z:\\home\\ole\\vodka\\plugins\\phone-kit.asi", L"Z:\\home\\ole\\vodka\\plugins", L"Z:\\home\\ole\\vodka",
          L"Z:\\home\\ole\\vodka\\phone_kit_host.log");
    if (join_path(out, sizeof out / sizeof out[0], L"C:\\long", L"name.log")) {
        wprintf(L"FAIL join_path accepted a result longer than its buffer\n");
        failures++;
    }
    wprintf(failures ? L"%d failure(s)\n" : L"paths_test: all passed\n", failures);
    return failures != 0;
}
