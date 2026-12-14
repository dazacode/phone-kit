# Writing a phone-kit app

A phone-kit app is a web page that runs on the GTA VI iFruit phone. This guide covers everything an
app can do. [examples/dazacode.phone-wallet](../examples/dazacode.phone-wallet) is a complete app to
copy from.

## Files

```
yourname.phone-hello/              the mod folder (Keystone needs it named after the id)
  mod.json
  scripts/phone_kit/apps/hello/    "hello" is the app id: a-z, 0-9 and -, up to 40 characters
    app.json
    index.html
    icon.png
```

`app.json`:

| Field | Required | Meaning |
| --- | --- | --- |
| `label` | yes | The name under the tile on the home screen |
| `entry` | no | The page to open, default `index.html` |
| `icon` | no | A square PNG for the tile, 128 x 128 works well |
| `files` | no | Files outside phone-kit the app may read or add to, see [Other mods' files](#other-mods-files) |

`mod.json`:

```json
{
  "spec": 1,
  "id": "yourname.phone-hello",
  "name": "Hello (phone-kit app)",
  "version": "1.0.0",
  "authors": ["yourname"],
  "license": "MIT",
  "kind": "data",
  "framework": { "id": "vise", "version": ">=0.5.2" },
  "entry": "scripts/phone_kit/apps/hello/app.json",
  "requires": { "dazacode.phone-kit": ">=0.1.0" },
  "builds": ["xbox-1.0.2.1"]
}
```

Check it with `keystone validate <folder>`.

## The screen

The page is 345 x 603 CSS pixels, drawn at 2x onto the handset's 690 x 1206 screen. Design for a
tall phone screen and avoid text under 13px. The page is scrolled, not resized, when it is taller.

**Recommended: shadcn-vi.** Add the two lines below and build with `sv-*` components. Your app then
looks like the shadcn-vi menus players already see in the game, and works with the controller out of the
box. [SHADCN-VI.md](SHADCN-VI.md) lists every component, theme and icon.

```html
<html lang="en" data-theme="zinc">
<link rel="stylesheet" href="/sdk/shadcn-vi/shadcn-vi.css">
<script src="/sdk/shadcn-vi/shadcn-vi.js"></script>
```

Without it, the SDK adds a base stylesheet with a dark theme and a few helpers (`.pk-screen`, `.pk-list`,
`.pk-row`, `.pk-muted`). Override its variables to restyle:

```css
:root { --pk-bg: #101418; --pk-surface: #1b2128; --pk-focus: #7fd1ff; --pk-radius: 10px; }
```

## Input

The player can't touch or click, so everything goes through focus:

- **D-pad / arrow keys** move focus to the nearest focusable thing in that direction: `a[href]`,
  `button`, `input`, `select`, `textarea`, anything with `data-focus` or a `tabindex`.
- **A / Enter** clicks the focused element: it presses buttons, flips checkboxes and switches, opens
  accordion rows, and steps through a select's options. On a text field it starts or stops typing.
- **Left / right** on a slider or a select changes its value instead of moving focus.
- An open `<dialog>` keeps focus inside it, and B closes it.
- **B / Backspace / Esc** stops typing, then goes back in the page's history, then closes the app.
- The focused element has the class `pk-focus`; a field being typed into has `pk-editing`.

Put `autofocus` on the element that should start focused. To handle B yourself, for example to close a
dialog, cancel the `phone-back` event:

```js
addEventListener('phone-back', (e) => {
  if (dialog.open) { dialog.close(); e.preventDefault(); }
});
```

`phone.on('pad', (button, repeat) => ...)` sees every button: `up`, `down`, `left`, `right`, `a`, `b`,
`x`, `y`. A held d-pad button repeats after 0.35 s, every 0.07 s; those presses come with `repeat` true.

### Your own cursor

A list such as a mod menu moves its own cursor. Set `phone.raw = true` and the SDK leaves the pad
alone: nothing is focused or pressed, B doesn't go back, and the keyboard's arrows, Enter and
Backspace/Esc arrive as `up`/`down`/`left`/`right`, `a` and `b`. Handle them in `phone.on('pad', ...)`
and call `phone.close()` yourself.

## The `phone` object

| Call | What it does |
| --- | --- |
| `phone.call(fn, ...args)` | Calls a game function. Returns a promise. Rejects with an `Error` on failure, or after 5 seconds without an answer |
| `phone.on(name, fn)` | Listens for an event. Returns a function that stops listening |
| `phone.emit(name, value)` | Sends an event to Luau scripts |
| `phone.close()` | Closes the app and returns to the home screen |
| `phone.log(text)` | Writes a line to `phone_kit_host.log` |

## Built-in game calls

| Call | Returns |
| --- | --- |
| `money.get` | `{ wallet, bank }` in dollars |
| `money.move(amount)` | Moves money from the wallet to the bank (positive) or back (negative). Never creates money. Returns the new `{ wallet, bank }` |
| `clock` | `{ hour, minute }` of the in-game clock |
| `notify(text)` | Shows a notice in the game |
| `phone.version` | phone-kit's version |

## Your own game calls

Any other name is sent to Luau scripts as a `phone_kit.call` event. Answer it from your mod's own
VISE script:

```lua
vise.events.on("phone_kit.call", function(c)
  if c.app ~= "hello" or c.fn ~= "hello.greet" then return end
  vise.events.emit("phone_kit.reply", { id = c.id, ok = true, v = "Hi, " .. tostring(c.args[1]) })
end)
```

Reply with `ok = false` and a message in `v` to reject the call. Only answer calls for your own app.

## Other mods' files

An app can work with a mod that knows nothing about phone-kit, if that mod reads or writes files.
Name each file in `app.json`, and the host gives the page those files and nothing else:

```json
"files": {
  "state":    { "paths": ["{mods}/some.mod/state.json", "{game}/some/state.json"], "access": "read" },
  "commands": { "paths": ["{mods}/some.mod/commands.txt"], "access": "append" }
}
```

`{mods}` is the Keystone mods folder and `{game}` the folder above it. The first path that exists is
used, else the first whose folder exists. Paths outside the game folder are ignored. `access` is
`read`, `append` or `write`.

| Call | What it does |
| --- | --- |
| `file.read(name)` | The file's text, or `null` if it doesn't exist. Up to 4 MiB |
| `file.append(name, text)` | Adds text to the end (`append` access). Up to 64 KiB a call |
| `file.write(name, text)` | Replaces the file in one step (`write` access) |

The host answers these itself; no game call is made. The VI Menu app
(`examples/dazacode.phone-vi-menu`) reads VI Menu's menu from `vi-menu_state.json` and sends picks
as lines in `vi-menu_cmd.txt`.

## Events

- From the page to Luau: `phone.emit("score", 10)` arrives as `phone_kit.app` with `{ app, name, v }`.
- From Luau to the page: `vise.events.emit("phone_kit.to_page", { name = "score", v = 10 })` reaches
  `phone.on("score", ...)` in the open app.

Payloads are JSON, up to 32 KiB.

## Rules

- Pages load only from `https://app.phone-kit/`. Navigating anywhere else is refused, and new windows
  are blocked. Bundle your scripts, styles and fonts with the app.
- `localStorage` and `IndexedDB` work and persist between sessions.
- Keep animations modest. Each change to the page becomes a new frame for the game to load.
- Don't ship game files, fonts or art from GTA VI with your app.

## Testing without the game

Build the host (`sh package.sh`), put your app under a test folder's `scripts/phone_kit/apps/`,
copy `mod/dazacode.phone-kit/scripts/phone_kit/sdk` next to it, and run:

```sh
host/target/release/phone-kit-host.exe --vise <test folder> --render hello --frames 3
```

The frames land in `<test folder>/scripts/phone_kit/frames/`. Without the game, calls go unanswered
unless you add `--demo`, which answers the built-in calls with sample money and time. `--pad
"down,down,a"` presses buttons one by one, 400 ms apart, starting 1.5 s after the page opens, so you can
check focus and flows. Previews use their own browser profile and never touch the storage of the apps in
the game. `--debug` turns on the web view's DevTools.
