# phone-kit

A framework for GTA VI mods that changes the iFruit phone while keeping it the game's own. Apps are
small web pages. Each one gets a tile on the phone's home screen, and when it opens it is drawn on the
handset's own screen, in the player's hand, and driven with the d-pad (or the arrow keys).

It runs on stock VISE (0.5.2 or later) and an unpatched port, and installs with Keystone like any mod.

## How it works

| Part | Where | What it does |
| --- | --- | --- |
| Runtime | `mod/dazacode.phone-kit/scripts/phone_kit_runtime.luau` | Adds the tiles, swaps the handset's screen for a render target while an app is open, draws the newest frame, sends pad presses to the page, answers game calls |
| Plugin | `plugin/` (C, VISE SDK) | Starts the web host with the first app and connects it to VISE's event bus |
| Web host | `host/` (Rust, WebView2) | Renders the open app off screen at 690 x 1206 and writes a JPEG only when the page changed |
| Page SDK | `mod/dazacode.phone-kit/scripts/phone_kit/sdk/` | `phone.call`, `phone.on`, `phone.emit`, `phone.close`, focus navigation, base style |

A still page costs the game nothing: frames are only written when the picture changes. In a spike,
VISE loaded 512 x 1024 JPEGs in about 5 ms each at a steady 30 frames a second.

## Making an app

An app is its own mod (kind `data`, framework `vise`, requires `dazacode.phone-kit`) that ships
`scripts/phone_kit/apps/<id>/` with an `app.json` (`label`, optional `entry` and `icon`) and its page.
See `examples/dazacode.phone-wallet`. Pages are served from `https://app.phone-kit/`; other sites are
not loaded.

Built-in game calls: `money.get`, `money.move(amount)`, `clock`, `notify(text)`, `phone.version`.
Any other name goes to Luau scripts as a `phone_kit.call` event; a script answers with
`vise.events.emit("phone_kit.reply", {id = id, ok = true, v = value})`.

## Building

`sh package.sh` builds the plugin (MSVC) and the host (Rust) and puts both mods in `dist/`.
`sh package.sh --install` also copies them into the game's mods folder, with the game closed.

## Limits

VISE adds at most 8 home-screen tiles and holds 16 pictures at once; phone-kit keeps 3 frames loaded.
WebView2 adds roughly 300 to 500 MB of memory while an app has been opened.
