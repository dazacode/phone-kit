"""Generates the parts of phone-kit's shadcn-vi kit that must match shadcn-vi exactly.

    python tools/gen_shadcn_vi.py <path to shadcn-vi checkout>

- The themes block in sdk/shadcn-vi/shadcn-vi.css: shadcn-vi's 11 presets (core.hpp, Theme::Preset),
  dark and light, as shadcn/ui's CSS variables.
- The icons block in sdk/shadcn-vi/shadcn-vi.js: shadcn-vi's Lucide icons (tools/make_assets.py) as SVG.

Run it again after shadcn-vi adds icons or themes. MIT OR Apache-2.0.
"""
import json
import pathlib
import re
import runpy
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SDK = ROOT / "mod" / "dazacode.phone-kit" / "scripts" / "phone_kit" / "sdk" / "shadcn-vi"

# Tailwind grey scales 50..950, as in shadcn-vi's core.hpp.
GRAYS = {
    "zinc": "FAFAFA F4F4F5 E4E4E7 D4D4D8 A1A1AA 71717A 52525B 3F3F46 27272A 18181B 09090B",
    "slate": "F8FAFC F1F5F9 E2E8F0 CBD5E1 94A3B8 64748B 475569 334155 1E293B 0F172A 020617",
    "stone": "FAFAF9 F5F5F4 E7E5E4 D6D3D1 A8A29E 78716C 57534E 44403C 292524 1C1917 0C0A09",
    "neutral": "FAFAFA F5F5F5 E5E5E5 D4D4D4 A3A3A3 737373 525252 404040 262626 171717 0A0A0A",
    "gray": "F9FAFB F3F4F6 E5E7EB D1D5DB 9CA3AF 6B7280 4B5563 374151 1F2937 111827 030712",
}
# Colour themes: base, primary (dark, light) and primary-foreground (dark, light), as in Theme::Preset.
COLOURS = {
    "blue": ("slate", ("3B82F6", "2563EB"), ("0F172A", "F8FAFC")),
    "green": ("zinc", ("22C55E", "16A34A"), ("052E16", "F0FDF4")),
    "orange": ("stone", ("EA580C", "F97316"), ("FAFAF9", "FAFAF9")),
    "rose": ("zinc", ("E11D48", "E11D48"), ("FFF1F2", "FFF1F2")),
    "violet": ("gray", ("6D28D9", "7C3AED"), ("F9FAFB", "F9FAFB")),
    "yellow": ("stone", ("FACC15", "FACC15"), ("422006", "422006")),
}
CHART_DARK = "1447E6 00BC7D FE9A00 AD46FF FF2056".split()
CHART_LIGHT = "F54900 009689 104E64 FFB900 FE9A00".split()


def tokens(gray: str, dark: bool) -> dict:
    g = ["#" + c for c in GRAYS[gray].split()]
    if dark:
        t = {
            "background": g[10], "foreground": g[0], "card": g[9], "card-foreground": g[0],
            "popover": g[9], "popover-foreground": g[0], "primary": g[2], "primary-foreground": g[9],
            "secondary": g[8], "secondary-foreground": g[0], "muted": g[8], "muted-foreground": g[4],
            "accent": g[8], "accent-foreground": g[0], "destructive": "#FF6467",
            "destructive-foreground": "#FFFFFF", "border": "rgb(255 255 255 / 0.1)",
            "input": "rgb(255 255 255 / 0.15)", "ring": g[5],
        }
        chart = CHART_DARK
    else:
        t = {
            "background": "#FFFFFF", "foreground": g[10], "card": "#FFFFFF", "card-foreground": g[10],
            "popover": "#FFFFFF", "popover-foreground": g[10], "primary": g[9], "primary-foreground": g[0],
            "secondary": g[1], "secondary-foreground": g[9], "muted": g[1], "muted-foreground": g[5],
            "accent": g[1], "accent-foreground": g[9], "destructive": "#E7000B",
            "destructive-foreground": "#FFFFFF", "border": g[2], "input": g[2], "ring": g[4],
        }
        chart = CHART_LIGHT
    for i, c in enumerate(chart):
        t[f"chart-{i + 1}"] = "#" + c
    return t


def theme_css() -> str:
    out = []
    names = list(GRAYS) + list(COLOURS)
    for name in names:
        for dark in (True, False):
            if name in GRAYS:
                t = tokens(name, dark)
            else:
                base, p, pf = COLOURS[name]
                t = tokens(base, dark)
                t["primary"] = t["ring"] = "#" + p[0 if dark else 1]
                t["primary-foreground"] = "#" + pf[0 if dark else 1]
            sel = f'[data-theme="{name}"]' if name != "zinc" else ':root, [data-theme="zinc"]'
            if not dark:
                sel = ", ".join(f"{s.strip()}.light" if s.strip() != ":root" else ":root.light" for s in sel.split(","))
            body = "".join(f"  --{k}: {v};\n" for k, v in t.items())
            out.append(f"{sel} {{\n{body}}}\n")
    return "".join(out)


def icon_svg(els, filled) -> str:
    parts = []
    for kind, a in els:
        if kind == "path":
            parts.append(f'<path d="{a}"/>')
        elif kind == "wpath":
            parts.append(f'<path d="{a[0]}" stroke-width="{a[1]}"/>')
        elif kind == "polygon":
            parts.append(f'<polygon points="{a}"/>')
        elif kind == "line":
            parts.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{a[2]}" y2="{a[3]}"/>')
        elif kind == "circle":
            parts.append(f'<circle cx="{a[0]}" cy="{a[1]}" r="{a[2]}"/>')
        elif kind == "rect":
            parts.append(f'<rect x="{a[0]}" y="{a[1]}" width="{a[2]}" height="{a[3]}" rx="{a[4]}"/>')
        elif kind == "srect":
            parts.append(f'<rect x="{a[0]}" y="{a[1]}" width="{a[2]}" height="{a[3]}" rx="{a[4]}" fill="currentColor" stroke="none"/>')
        elif kind == "solid":  # a filled polygon grown by its radius: round joins do the rounding
            parts.append(f'<polygon points="{a[0]}" fill="currentColor" stroke-width="{2 * a[1]}"/>')
        else:
            raise SystemExit(f"unknown icon element {kind}")
    return ("F" if filled else "") + "".join(parts)


def replace_block(path: pathlib.Path, start: str, end: str, body: str) -> None:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if not pattern.search(text):
        raise SystemExit(f"{path}: markers {start} ... {end} not found")
    path.write_text(pattern.sub(lambda _: start + "\n" + body + end, text), encoding="utf-8", newline="\n")


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    src = pathlib.Path(sys.argv[1]) / "tools" / "make_assets.py"
    old_argv = sys.argv
    sys.argv = [str(src)]
    icons = runpy.run_path(str(src), run_name="shadcn_vi_assets")["ICONS"]
    sys.argv = old_argv

    replace_block(SDK / "shadcn-vi.css", "/* <themes> generated by tools/gen_shadcn_vi.py */",
                  "/* </themes> */", theme_css())
    lines = [f"    {json.dumps(name)}: {json.dumps(icon_svg(els, filled))},"
             for name, (els, filled) in sorted(icons.items())]
    replace_block(SDK / "shadcn-vi.js", "  // <icons> generated by tools/gen_shadcn_vi.py", "  // </icons>",
                  "  const ICONS = {\n" + "\n".join(lines) + "\n  };\n")
    print(f"{len(GRAYS) + len(COLOURS)} themes, {len(icons)} icons")


if __name__ == "__main__":
    main()
