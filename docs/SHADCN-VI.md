# shadcn-vi for phone-kit

phone-kit ships a web version of [shadcn-vi](https://github.com/dazacode/shadcn-vi), the shadcn/ui
design system for GTA VI mods. A phone app that uses it looks like the shadcn-vi menus and panels in the
game, with the same theme names and colours, the same Lucide icons, and the same component names.

It's **optional and recommended**. Apps that skip it keep phone-kit's plain base style, and any CSS
or framework still works.

<p align="center"><img src="images/shadcn-vi-gallery.jpg" width="300" alt="shadcn-vi components on the phone: buttons, badges, an alert, list items, tabs, a search field, a switch, a checkbox and a slider">
&nbsp;&nbsp;<img src="images/wallet.jpg" width="300" alt="The Wallet example app built with shadcn-vi"></p>

## Use it

```html
<!doctype html>
<html lang="en" data-theme="green">
<head>
  <link rel="stylesheet" href="/sdk/shadcn-vi/shadcn-vi.css">
  <script src="/sdk/shadcn-vi/shadcn-vi.js"></script>
</head>
<body>
  <main class="sv-screen">
    <h1 class="sv-h2">Hello</h1>
    <button class="sv-button sv-block" autofocus><i data-icon="check"></i>Done</button>
  </main>
</body>
</html>
```

The files come with phone-kit, so there's nothing to bundle. They load from `https://app.phone-kit/sdk/`.

## Themes

Set `data-theme` on `<html>` to one of shadcn-vi's presets, and add `class="light"` for the light version:

`zinc` (default) · `slate` · `stone` · `neutral` · `gray` · `blue` · `green` · `orange` · `rose` · `violet` · `yellow`

The colours are shadcn/ui's CSS variables (`--background`, `--foreground`, `--card`, `--primary`,
`--muted-foreground`, `--border`, `--ring`, `--chart-1` to `--chart-5` and the rest), so CSS written for
shadcn/ui reads them as is. `sv.theme("rose", { light: true })` switches at run time.

## Components

| shadcn/ui | phone-kit markup |
| --- | --- |
| Button | `<button class="sv-button">`, variants `sv-secondary` `sv-outline` `sv-ghost` `sv-destructive` `sv-link`, sizes `sv-sm` `sv-lg` `sv-icon-btn`, full width `sv-block` |
| Button Group | `<div class="sv-button-group">` around buttons |
| Badge | `<span class="sv-badge">`, variants `sv-secondary` `sv-outline` `sv-destructive` |
| Card | `.sv-card` with `.sv-card-header` (`.sv-card-title`, `.sv-card-description`, `.sv-card-action`), `.sv-card-content`, `.sv-card-footer` |
| Material | `.sv-material`, shadcn-vi's Apple-style panel |
| Separator | `<div class="sv-separator">`, `sv-vertical` |
| Alert | `.sv-alert` with an icon, `.sv-alert-title`, `.sv-alert-description`; `sv-destructive` |
| Avatar | `<span class="sv-avatar">JL</span>` or with an `<img>`; `sv-lg` |
| Item | `.sv-item` with `.sv-item-media`, `.sv-item-content` (`.sv-item-title`, `.sv-item-description`), `.sv-item-actions`; group them in `.sv-item-group` |
| Input, Textarea, Select | `.sv-input`, `.sv-textarea`, `.sv-select`; `.sv-input-group` for an icon inside |
| Label, Field | `.sv-label`, `.sv-field` with `.sv-field-description` |
| Checkbox, Radio Group, Switch | `<input type="checkbox" class="sv-checkbox">`, `class="sv-radio"`, `class="sv-switch"`; wrap in `<label class="sv-choice">` |
| Slider | `<input type="range" class="sv-slider">` |
| Progress | `<div class="sv-progress">` and `sv.progress(el, 0.4)` |
| Tabs | `.sv-tabs-list` of `<button class="sv-tab" aria-controls="panel-id">`; panels `.sv-tab-panel` |
| Toggle, Toggle Group | `<button class="sv-toggle" aria-pressed="false">`; `.sv-toggle-group`, `data-single` for one at a time |
| Accordion | `.sv-accordion` around `<details><summary>` |
| Table | `<table class="sv-table">` |
| Dialog, Drawer | `<dialog class="sv-dialog">` / `class="sv-drawer"` with `.sv-dialog-title`, `.sv-dialog-description`, `.sv-dialog-footer`; `sv.dialog(el).open()` |
| Sonner | `sv.toast("Saved", { type: "success", description })` |
| Kbd | `<span class="sv-kbd">A</span>`; `.sv-key-hint` and `.sv-hints` for a row of button hints |
| Skeleton, Spinner, Empty | `.sv-skeleton`, an icon with `.sv-spinner`, `.sv-empty` |
| Dot | `<span class="sv-dot">`, `sv-primary` `sv-destructive` |
| Typography | `.sv-h1` `.sv-h2` `.sv-h3` `.sv-lead` `.sv-muted` `.sv-small` `.sv-num` |
| Layout | `.sv-screen` `.sv-header` `.sv-stack` `.sv-row` `.sv-grid-2` `.sv-grow` |

Components that need a mouse (hover card, context menu, menubar, resizable) are left out. On a phone
driven by a d-pad, use an item list or a drawer instead.

## Icons

`<i data-icon="music"></i>` becomes the icon. `sv.icon("music")` returns one as an element, and
`sv.icons` lists all of them. These are shadcn-vi's Lucide set, under the same names:

`alert-triangle` `arrow-down` `arrow-right` `arrow-up` `arrow-up-down` `bell` `calendar` `car` `check`
`chevron-down` `chevron-left` `chevron-right` `chevron-up` `circle-check` `circle-x` `copy` `credit-card`
`external-link` `eye` `file` `gamepad` `heart` `home` `inbox` `info` `loader` `log-out` `mail` `map-pin`
`menu` `minus` `moon` `more-horizontal` `music` `pause` `play` `plus` `radio` `repeat` `search` `settings`
`shuffle` `skip-back` `skip-forward` `smile` `star` `sun` `terminal` `trash` `user` `volume` `x`, the
filled media glyphs (`play-fill`, `pause-fill`, `forward-fill`, `backward-fill`, `speaker-fill`, ...),
and a few more.

`.sv-icon-lg` (20 px) and `.sv-icon-xl` (24 px) make them bigger.

## The controller

The focus ring is shadcn's `focus-visible` ring, so the focused control always shows it. With the
controller:

- **A** presses buttons, tabs and toggles, flips switches and checkboxes, steps through a select, and opens an accordion row.
- **Left and right** move a slider or change a select.
- **B** closes an open dialog or drawer before it goes back.
- An open dialog keeps focus inside it.

## Keeping it in step with shadcn-vi

The theme colours and the icons are generated from shadcn-vi itself:

```sh
python tools/gen_shadcn_vi.py <path to a shadcn-vi checkout>
```

CI runs this against shadcn-vi's main branch and fails if the files here differ, so a new shadcn-vi
icon or theme shows up as a failing check until it's brought over.
