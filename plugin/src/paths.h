/* Folder names derived from the plugin's own path, shared by phone_kit.c and tests\paths_test.c.
 *
 * VISE can sit at the root of a drive (a runner that maps a drive letter to its folder). Its folder
 * is then "S:\", never "S:": the bare form means the current folder on drive S. */
#ifndef PHONE_KIT_PATHS_H
#define PHONE_KIT_PATHS_H

#include <wchar.h>

static int ends_with_sep(const wchar_t *dir)
{
    size_t n = wcslen(dir);
    return n > 0 && dir[n - 1] == L'\\';
}

/* The web host's command line. A trailing backslash in vise_dir is doubled inside the quotes, or
 * it would escape the closing quote. Returns 0 if it does not fit. */
static int host_command_line(wchar_t *out, size_t cap, const wchar_t *exe, const wchar_t *vise_dir,
                             unsigned long pid)
{
    int n = swprintf(out, cap, L"\"%ls\" --vise \"%ls%ls\" --pid %lu", exe, vise_dir,
                     ends_with_sep(vise_dir) ? L"\\" : L"", pid);
    return n > 0 && (size_t)n < cap;
}

/* dir\name, without doubling the separator after a drive root. Returns 0 if it does not fit. */
static int join_path(wchar_t *out, size_t cap, const wchar_t *dir, const wchar_t *name)
{
    int n = swprintf(out, cap, L"%ls%ls%ls", dir, ends_with_sep(dir) ? L"" : L"\\", name);
    return n > 0 && (size_t)n < cap;
}

/* From the plugin's file path (...\plugins\phone-kit.asi), its folder and the folder above it
 * (VISE's own). Returns 0 if the path has fewer than two separators. */
static int split_dirs(const wchar_t *module, wchar_t *plugins_dir, wchar_t *vise_dir, size_t cap)
{
    wchar_t *slash;
    if (wcscpy_s(plugins_dir, cap, module))
        return 0;
    slash = wcsrchr(plugins_dir, L'\\');
    if (!slash)
        return 0;
    *slash = 0;
    if (wcscpy_s(vise_dir, cap, plugins_dir))
        return 0;
    slash = wcsrchr(vise_dir, L'\\');
    if (!slash)
        return 0;
    if (slash == vise_dir + 2 && vise_dir[1] == L':')
        slash[1] = 0;
    else
        *slash = 0;
    return 1;
}

#endif
