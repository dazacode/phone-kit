# Changelog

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
