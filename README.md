# phone-kit

**Web apps for the GTA VI phone.** phone-kit is an open-source framework for GTA 6 PC mods that adds
your own apps to the in-game iFruit phone. Apps are written in HTML, CSS and JavaScript, get a tile on
the phone's home screen, and draw on the handset's own screen, in the player's hand, controlled with
the d-pad or the keyboard. The rest of the phone stays the game's own.

[![CI](https://github.com/dazacode/phone-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/dazacode/phone-kit/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/dazacode/phone-kit)](https://github.com/dazacode/phone-kit/releases/latest)
[![License: MIT OR Apache-2.0](https://img.shields.io/badge/license-MIT%20OR%20Apache--2.0-blue)](#license)

[Website](https://dazacode.github.io/phone-kit/) · [Download](https://github.com/dazacode/phone-kit/releases/latest) · [Write an app](docs/APPS.md) · [Design notes](docs/DESIGN.md)

<p align="center"><img src="docs/images/wallet.jpg" width="260" alt="The Wallet example app, built with shadcn-vi: total balance, cash and bank, deposit and withdraw tabs, amounts and a recent transfer">
&nbsp;<img src="docs/images/vi-menu.jpg" width="260" alt="VI Menu on the phone: the Player page of the mod menu with toggles, a value being changed and a locked feature">
&nbsp;<img src="docs/images/shadcn-vi-gallery.jpg" width="260" alt="shadcn-vi components on the phone: buttons, badges, an alert, list items, tabs, a search field, a switch, a checkbox and a slider"></p>
<p align="center"><sub>The Wallet and VI Menu examples and the shadcn-vi components, rendered by phone-kit at the phone's screen size.</sub></p>

## Features

- **Faithful to the stock phone.** phone-kit adds tiles to the iFruit home screen and borrows the
  handset's screen only while one of its apps is open. Closing the app gives the screen back.
- **Apps are web pages.** Any HTML, CSS and JavaScript works, with no build step. Pages load from a
  local folder over `https://app.phone-kit/` and can't reach other sites.
- **Controller first.** The d-pad moves focus between buttons, links and fields, A presses, B goes back.
  Typing works on the keyboard.
- **shadcn-vi built in (optional, recommended).** The same shadcn/ui design system as
  [shadcn-vi](https://github.com/dazacode/shadcn-vi) menus in the game: 11 themes, Lucide icons, and
  buttons, cards, tabs, toggles, lists, dialogs and toasts that work with the controller.
- **Calls into the game.** `await phone.call("money.get")` returns the player's cash and bank balance.
  Your own Luau script can answer any other call.
- **Costs nothing while still.** A new frame is sent only when the page changes. The web view starts
  the first time an app opens, not with the game.
- **Drives other mods.** An app can read and add to files other mods use, named in its `app.json`.
  The VI Menu example puts the whole [VI Menu](https://github.com/dazacode/vi-menu) mod menu on the
  phone this way, with no phone-kit code in VI Menu.
- **Plays well with other mods.** It needs no port patch and no change to Keystone. It installs as
  ordinary mods next to apps like Palmshift.

## Requirements

- A GTA VI PC port, such as VODKA or larp, on the Xbox Series build 1.0.2.1
- [VISE](https://github.com/letilav0/VISE) 0.5.2 or later
- Windows 10 or 11 with the Microsoft Edge WebView2 runtime (it comes with Windows 11)
- [Keystone](https://github.com/dazacode/keystone) to install it (recommended)

## Install

1. Download `dazacode.phone-kit-<version>.zip` and the example app `dazacode.phone-wallet-<version>.zip`
   from the [latest release](https://github.com/dazacode/phone-kit/releases/latest).
2. Unzip both into your game's `mods\` folder, one folder each.
3. Run `keystone check`, then `keystone play`.
4. In the game, open the phone. The **Wallet** tile is on the home screen.

For VI Menu on the phone, also unzip `dazacode.phone-vi-menu-<version>.zip`, with
[VI Menu](https://github.com/dazacode/vi-menu/releases/latest) 0.3.0 or newer installed. The d-pad
moves, left and right change values, A selects and B goes back, like any mod menu.

## Write an app

An app is a folder with an `app.json` and a web page:

```
scripts/phone_kit/apps/hello/
  app.json      {"label": "Hello", "icon": "icon.png"}
  index.html
  icon.png      128 x 128, optional
```

```html
<main class="pk-screen">
  <h1>Hello</h1>
  <button id="time" autofocus>What time is it?</button>
</main>
<script>
  document.getElementById('time').onclick = async () => {
    const { hour, minute } = await phone.call('clock');
    phone.call('notify', `It's ${hour}:${String(minute).padStart(2, '0')}`);
  };
</script>
```

For the shadcn-vi look, add two lines to the page's `<head>` and use `sv-*` classes
(see [docs/SHADCN-VI.md](docs/SHADCN-VI.md)):

```html
<link rel="stylesheet" href="/sdk/shadcn-vi/shadcn-vi.css">
<script src="/sdk/shadcn-vi/shadcn-vi.js"></script>
```

Ship it as its own mod: kind `data`, framework `vise`, `requires` `dazacode.phone-kit`. The
[app guide](docs/APPS.md) covers the page SDK, game calls, events, style and packaging.

## How it works

| Part | Language | Role |
| --- | --- | --- |
| [Runtime](mod/dazacode.phone-kit/scripts/phone_kit_runtime.luau) | Luau (VISE) | Adds the tiles, puts a render target on the handset while an app is open, draws the newest frame, sends button presses to the page and answers game calls |
| [Plugin](plugin/) | C (VISE SDK) | Starts the web host when the first app opens and connects it to VISE's event bus |
| [Web host](host/) | Rust (WebView2) | Renders the open app off screen at 690 x 1206 and writes a JPEG only when the page changed |
| [Page SDK](mod/dazacode.phone-kit/scripts/phone_kit/sdk/) | JavaScript, CSS | `phone.call`, `phone.on`, `phone.emit`, `phone.close`, focus navigation and a base style |
| [shadcn-vi kit](mod/dazacode.phone-kit/scripts/phone_kit/sdk/shadcn-vi/) | CSS, JavaScript | shadcn-vi's themes, icons and components for pages; optional |

<p align="center"><img src="docs/images/wallet-in-game.jpg" width="400" alt="The Wallet app built with shadcn-vi on the GTA VI phone in the player's hand, lit by the scene">
&nbsp;<img src="docs/images/vi-menu-in-game.jpg" width="400" alt="The VI Menu app on the GTA VI phone in the player's hand: the mod menu's main page with Player selected"></p>
<p align="center"><sub>The Wallet and VI Menu examples in game, on the phone's own screen (VODKA 0.7.1, VISE 0.5.2). The way a
script screen goes on the handset was worked out by vise-trailer and <a href="https://github.com/Piixell/Palmshift">Palmshift</a>.</sub></p>

The pieces talk in JSON lines. A frame VISE loads takes about 5 ms, and the spike held a steady
30 frames a second. [docs/DESIGN.md](docs/DESIGN.md) has the measurements and the protocol.

## Build from source

You need Visual Studio 2022 Build Tools (C++), Rust stable and Git Bash.

```sh
sh package.sh            # builds the plugin and the host, puts both mods in dist/
sh package.sh --install  # also copies them into the game's mods folder (close the game first)
```

To check a page without the game, render it to JPEG files. `--demo` answers game calls with sample
money, and `--pad` presses buttons in order:

```sh
host/target/release/phone-kit-host.exe --vise <folder with scripts/phone_kit> --render wallet --frames 120 --demo --pad "right,a,down,a,down,a"
```

## Limits

- VISE adds at most 32 home-screen tiles (8 before VISE 0.6.0), shared with other mods.
- VISE holds 16 pictures at once, shared with other mods. phone-kit uses one per app icon, and an open app keeps
  3 frames and needs a fourth free picture to load the next. In game, VISE's own UI took 2, so about 10 apps fit
  before an open app's screen stops updating.
- The web view uses roughly 300 to 500 MB of memory once an app has been opened.
- Pages show at 15 to 30 frames a second, which suits apps more than video.

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). For security
problems, see [SECURITY.md](SECURITY.md).

## Credits

- [shadcn-vi](https://github.com/dazacode/shadcn-vi): the design system for apps, after
  [shadcn/ui](https://ui.shadcn.com) by shadcn, with [Lucide](https://lucide.dev) icons (ISC).
- [VISE](https://github.com/letilav0/VISE) by letilav0: the scripting runtime, phone hooks and pictures phone-kit builds on.
- vise-trailer and [Palmshift](https://github.com/Piixell/Palmshift) by Piixell: they worked out how
  to put a script render target on the handset. phone-kit's code for this is its own.
- FiveM phone resources such as npwd: the model of one web page per app with a message bridge.

## License

phone-kit is dual-licensed under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at your option.
See [NOTICE.md](NOTICE.md) for third-party notices.

phone-kit contains no game files or game code. It is a community project, not affiliated with or
endorsed by Rockstar Games or Take-Two Interactive. "Grand Theft Auto", "GTA" and "iFruit" are
trademarks of their owners, used here only to say which game this works with. It is for single-player
use.
