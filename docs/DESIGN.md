# phone-kit design

phone-kit changes the stock iFruit phone in GTA VI while staying faithful to it. The game's own
phone stays the game's: its home screen, its apps, its speed. What phone-kit adds goes through
VISE's phone hooks (tiles, words, icons, the call screen), and new screens are web pages drawn
on the handset's own display.

Constraints:
- No changes to Keystone and no patched port. A phone-kit mod is an ordinary VISE mod, and
  Keystone hands its `plugins\` and `scripts\` to VISE as it does for any VISE mod.
- Reuse what exists: WebView2 renders the pages, VISE's pictures and event bus move frames and
  messages, the game's own render-target calls put a picture on the handset (the sequence
  vise-trailer and Palmshift worked out).
- No Rockstar art or fonts in this repository.

## Measured (2026-12-13, VISE 0.5.2, VODKA 0.7.1, RTX 4060)

A picture swapped in every tick: 30 frames/s (the game's own rate at the time), `picture_load`
of a 512 x 1024 JPEG about 5 ms on the game thread, `picture_release` 0.2 ms, no refusals, no
leak over about 600 swaps (spike/dazacode.phone-frame-test).

So a frame is only sent when the page changed: a still screen costs nothing.

## On the handset

![The Wallet example on the handset in game, VODKA 0.7.1, VISE 0.5.2](images/wallet-in-game.jpg)

phone-kit 0.2.0 on stock VODKA 0.7.1 and VISE 0.5.2 (2026-12-14): a script render target swapped
onto the phone entity, drawn every tick from the web host's newest frame, and given back on close.
The native sequence is the one Palmshift and vise-trailer use; the code is phone-kit's own.

Game natives may only be called inside `vise.on_tick`. Event handlers (`phone_kit.host`) run outside
it, so built-in game calls are queued there and answered on the next tick.

## Parts

| Part | Where | Does |
|---|---|---|
| Web host | `host/` (Rust, WebView2) | One hidden WebView2 for all apps. Renders the open app at 690 x 1206, captures a JPEG when the page changed, writes it to `scripts/phone_kit/frames/`, says so on stdout. Takes input and messages on stdin. Reads app manifests. |
| Plugin | `plugin/` (C, VISE SDK ABI 1.6) | Starts the host when the first app opens, in a job object so it dies with the game. Passes stdout lines to Luau as `phone_kit.host` events and `phone_kit.to_host` events to stdin. Keyboard keys for text fields. |
| Runtime | `scripts/phone_kit_runtime.luau` | Registers a tile per app, puts a render target on the handset while an app is open, draws the newest frame on it, takes the d-pad, A, B, X and Y from the game and sends them to the page, answers game calls. |
| Page SDK | `scripts/phone_kit/sdk/phone-kit.js`, `.css` | Injected into every app page: d-pad focus navigation, `phone.call()` / `phone.on()`, a phone-like base style. |
| Apps | `scripts/phone_kit/apps/<id>/` | `app.json` + `index.html` (+ `icon.png`). An app is its own Keystone mod that ships this folder; no Luau needed. |

## Protocol (stdin/stdout, one JSON object per line)

Runtime to host: `{"t":"open","app":"<id>"}`, `{"t":"close"}`, `{"t":"pad","b":"up|down|left|right|a|b|x|y"}`,
`{"t":"key","vk":65,"ch":"a"}`, `{"t":"reply","id":7,"ok":true,"v":...}`, `{"t":"event","name":"...","v":...}`.

Host to runtime: `{"t":"apps","list":[{"id":...,"label":...,"icon":...}]}`, `{"t":"frame","path":"phone_kit/frames/f3.jpg"}`,
`{"t":"call","id":7,"app":"<id>","fn":"bank.balance","args":[...]}`, `{"t":"exit"}` (page asked to close), `{"t":"log","m":"..."}`.

## Budgets

- VISE holds 16 pictures for all mods together. phone-kit uses one per app icon plus three
  frames, and a fourth while the next frame loads. Palmshift uses about nine.
- VISE's phone takes at most 32 added tiles from all mods together (8 before VISE 0.6.0), so with
  16 pictures, pictures run out first.
- The script folder watch counts top-level entries (128): phone-kit adds two.
- WebView2 adds roughly 300-500 MB while an app is open; the host starts on the first open.

## Not possible in VISE 0.5.2

Hiding stock apps, writing phone texts or reminders, full-size wallpapers (over 512 px crash the
game's image path), opening an app from a script.
