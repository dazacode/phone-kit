# Changelog

## Unreleased

- Fix: with VISE at the root of a drive (`S:\plugins\phone-kit.asi`, as a runner that maps a drive
  letter to its folder has it), the web host got `--vise S:`, which Windows reads as the current folder
  on drive S, and stopped with "S: has no scripts folder". The VISE folder is now `S:\`, its trailing
  backslash is doubled inside the quoted argument, and the host's log path has no doubled separator.
  Path building is in `plugin/src/paths.h`, tested by `plugin/tests/paths_test.c`, which `build.cmd`
  runs.
- Fix (#3): with the runner at or right below a drive root (`E:\VODKA`, `S:\`), every file an app named
  in `app.json` was dropped. `{mods}` and `{game}` now stop at the drive root, which then bounds the
  paths; `..`, other drives and paths outside it are still refused. Tested in the host's unit tests.
- `plugin/build-xwin.sh` builds the plugin and the test on Linux with clang-cl and the MSVC CRT and
  Windows SDK from cargo-xwin, and runs the test under `$WINE` when it is set.

## 0.3.0 (2026-12-14)

- README and website show VI Menu on the phone in game.

- New example: **VI Menu on the phone** (`dazacode.phone-vi-menu`). Every page, toggle, value and
  spawner of the [VI Menu](https://github.com/dazacode/vi-menu) mod menu (0.3.0 or newer), drawn with
  shadcn-vi and driven like a mod menu.
- Apps can use other mods' files: `files` in `app.json` names them, and `file.read`, `file.append` and
  `file.write` reach only those, inside the game folder.
- `phone.raw = true` lets a page move its own cursor; the keyboard then arrives as pad buttons too.
- A held d-pad button repeats (after 0.35 s, every 0.07 s), and `phone.on('pad', (b, repeat) => ...)`
  says which presses are repeats.

## 0.2.1 (2026-12-14)

- Fix: built-in game calls (`money.get`, `money.move`, `clock`, `notify`) failed in game, so the Wallet
  showed no balances. They called game natives from an event handler, outside VISE's script tick. They
  now run on the next tick, and a failure is logged to `vise.log`.
- README, website and preview card show the Wallet in game.

## 0.2.0 (2026-12-14)

- shadcn-vi for phone apps (optional, recommended): the shadcn/ui design system from
  [shadcn-vi](https://github.com/dazacode/shadcn-vi) as `sdk/shadcn-vi/`. It has shadcn-vi's 11 themes
  in dark and light, its 70 Lucide icons, and about 30 components built for the controller: buttons,
  badges, cards, alerts, items, inputs, switches, checkboxes, sliders, tabs, toggles, accordions,
  tables, dialogs, drawers and Sonner toasts. Themes and icons are generated from shadcn-vi, and CI
  keeps them in step. See docs/SHADCN-VI.md.
- The Wallet example is rebuilt with shadcn-vi: total balance, deposit and withdraw tabs, three
  amounts, recent transfers and toasts.
- Controller: A flips checkboxes and switches, opens accordion rows and steps through selects. Left and
  right change sliders and selects. An open dialog keeps focus inside it, and B closes it.
- The base style no longer treats checkboxes, radios and sliders as text fields, and gives way to any
  component style.
- Host: `--demo` answers built-in calls with sample data, and `--pad` presses buttons in order, for
  previews without the game. Previews use their own browser profile.

## 0.1.0 (2026-12-14)

First release.

- Apps get a tile on the iFruit home screen and draw on the handset's own screen while open.
- Page SDK: `phone.call`, `phone.on`, `phone.emit`, `phone.close`, `phone.log`, d-pad focus navigation,
  keyboard typing and a base style.
- Built-in game calls: `money.get`, `money.move`, `clock`, `notify`, `phone.version`. Other calls go to
  Luau scripts as `phone_kit.call` events.
- The web host starts with the first app, sends frames only when the page changes, and ends with the game.
- Closing an app waits for the game to stop drawing the app's screen before freeing it. This fixes a
  crash seen in testing right after closing an app.
- Example app: Wallet (cash and bank balances, deposit and withdraw).
