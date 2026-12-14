# Changelog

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
