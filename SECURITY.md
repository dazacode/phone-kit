# Security

phone-kit runs a web view inside the game's process tree, so it keeps pages on a short leash:

- Pages load only from the local `https://app.phone-kit/` host, mapped to the `scripts\phone_kit` folder.
  Navigation to any other address is cancelled, and new windows are blocked.
- Messages are only accepted from pages on that host.
- The web host is started by the plugin in a job object, so it ends when the game ends.
- Game calls are a fixed list. `money.move` only moves money between the player's own wallet and bank.

Apps are code. Install apps only from people you trust, as with any mod.

## Reporting a problem

Please report security problems privately through
[GitHub's private vulnerability reporting](https://github.com/dazacode/phone-kit/security/advisories/new),
not in a public issue. You'll get an answer within a week.
