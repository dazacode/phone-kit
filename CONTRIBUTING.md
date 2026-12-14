# Contributing to phone-kit

Thanks for helping. Bug reports, new built-in game calls, SDK improvements, apps and docs are all welcome.

## Reporting a bug

Open an issue with:

- what you did and what happened (a screenshot helps)
- your port and its version, your VISE version and phone-kit's version
- the `[phone-kit]` lines from `mods\letilav0.vise\vise.log`
- `mods\letilav0.vise\phone_kit_host.log`
- for a crash, the port's crash log

## Making a change

1. Fork the repo and make a branch.
2. Build with `sh package.sh` (Visual Studio 2022 Build Tools, Rust stable, Git Bash).
3. Check that the plugin builds without warnings (`/W4 /WX`) and the host with `cargo clippy`.
4. If you changed the runtime, run VISE's checker:
   `python tools/validate-luau-scripts.py --strict mod/dazacode.phone-kit/scripts/phone_kit_runtime.luau`
   from the VISE runner bundle.
5. Test in the game: open an app, use it, close it with B, put the phone away with an app open.
6. Open a pull request saying what you changed and how you tested it.

## Ground rules

- No game files, game code, Rockstar art or fonts in the repo.
- New natives must be in VISE's native profile and called by name.
- Code you contribute is licensed under MIT OR Apache-2.0, like the rest of the project.
- Don't copy code from projects whose license doesn't allow it. Credit ideas you build on.
