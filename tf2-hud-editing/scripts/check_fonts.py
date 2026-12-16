#!/usr/bin/env python3
"""Check a HUD's fonts for problems that only show on Linux, from any OS.

    python check_fonts.py <hud root>

Reads every .res/.txt under the HUD for CustomFontFiles entries and Fonts blocks, opens the font files with
fontTools (pip install fonttools), and reports:

  - font file paths with capitals: on Linux the file is never loaded, with no error
  - registered paths that aren't a .ttf/.otf, and font files the HUD ships but never registers (Windows may have
    the font installed; Linux doesn't)
  - font names that aren't a family name of any HUD font file (on Linux): the font falls back to another one
  - Linux names shared by several HUD files, with the weight each block asks for: the weight picks the file

The rules are in references/hud-basics.md, "Fonts on Linux". A name the HUD doesn't ship (Verdana, Tahoma, a font
the game provides) is listed as "not in the HUD", not as an error. Exit code 1 if anything is an error.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

try:
    from fontTools.ttLib import TTFont
except ImportError:
    sys.exit("needs fontTools: pip install fonttools")

KV_TOKEN = re.compile(r'"((?:[^"\\]|\\.)*)"|(\{)|(\})|(\[\$?!?\$?\w+\])|//[^\n]*|([^\s{}"]+)')


def parse(text):
    """KeyValues to nested lists of (key, value, condition), where value is a str or a list."""
    stack, cur, pending, last = [], [], None, None
    for m in KV_TOKEN.finditer(text):
        s, ob, cb, cond, bare = m.groups()
        if m.group(0).startswith("//"):
            continue
        if cond:
            if last is not None:
                k, v, _ = cur[last]
                cur[last] = (k, v, cond)
            continue
        if ob:
            child = []
            cur.append((pending or "", child, None))
            stack.append(cur)
            cur, pending, last = child, None, None
        elif cb:
            if stack:
                cur = stack.pop()
                last = len(cur) - 1
            pending = None
        else:
            tok = s if s is not None else bare
            if pending is None:
                pending = tok
            else:
                cur.append((pending, tok, None))
                last, pending = len(cur) - 1, None
    return cur


def on_linux(cond):
    return cond is None or cond.lower() in ("[$linux]", "[$posix]", "[!$windows]", "[!$win32]", "[!$x360]", "[!$osx]")


def first(block, key, linux=True):
    """The value the game uses: the first key that applies on this OS."""
    for k, v, c in block:
        if k.lower() == key and isinstance(v, str) and (on_linux(c) if linux else c is None or "win" in c.lower()):
            return v
    return None


def walk(nodes, path=()):
    for k, v, c in nodes:
        if isinstance(v, list):
            yield path + (k.lower(),), k, v
            yield from walk(v, path + (k.lower(),))


def families(font_path):
    """fontconfig's family names for a file: name IDs 16 and 1 (not the full name, ID 4)."""
    out = set()
    try:
        f = TTFont(font_path, lazy=True, fontNumber=0)
    except Exception as e:  # noqa: BLE001
        return None, str(e)
    for rec in f["name"].names:
        if rec.nameID in (1, 16, 21):
            try:
                out.add(rec.toUnicode().strip())
            except UnicodeDecodeError:
                pass
    weight = f["OS/2"].usWeightClass if "OS/2" in f else 400
    return {n.lower() for n in out}, weight


def full_names(font_path):
    """Name ID 4 (full name) and 6 (PostScript name): Windows can match these, Linux can't."""
    try:
        f = TTFont(font_path, lazy=True, fontNumber=0)
    except Exception:  # noqa: BLE001
        return set()
    return {r.toUnicode().strip().lower() for r in f["name"].names if r.nameID in (4, 6)}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    hud = Path(sys.argv[1]).resolve()
    errors, notes = [], []
    registered = {}            # lowercase relative path -> (actual file, where)
    fonts_used = defaultdict(set)   # linux name -> {(weight, where)}
    for f in sorted(list(hud.rglob("*.res")) + list(hud.rglob("*.txt"))):
        try:
            tree = parse(f.read_text(encoding="utf-8", errors="replace"))
        except Exception:  # noqa: BLE001
            continue
        rel = f.relative_to(hud)
        for path, key, block in walk(tree):
            if len(path) >= 2 and path[-2] == "customfontfiles":
                p = first(block, "font")
                if p:
                    registered.setdefault(p.replace("\\", "/"), str(rel))
            elif len(path) >= 3 and path[-3] == "fonts":
                name = first(block, "name")
                if name:
                    fonts_used[name.lower()].add((first(block, "weight") or "0", f"{rel} {path[-2]}"))
    fam_files = defaultdict(list)  # family -> [(file, weight class)]
    full_of = {}                   # full name -> (file, its families)
    for p, where in sorted(registered.items()):
        if Path(p).suffix.lower() not in (".ttf", ".otf"):
            errors.append(f"registered path isn't a font file: {p}  [{where}]")
            continue
        if p.lower() != p:
            errors.append(f"capitals in font path (never loads on Linux): {p}  [{where}]")
        target = next((c for c in [hud / p] if c.exists()), None)
        if target is None:
            low = {str(x.relative_to(hud)).lower(): x for x in hud.rglob("*") if x.suffix.lower() in (".ttf", ".otf")}
            target = low.get(p.lower())
            if target is None:
                notes.append(f"not in the HUD (game or another folder?): {p}  [{where}]")
                continue
            errors.append(f"path case doesn't match the file: {p} -> {target.relative_to(hud)}  [{where}]")
        fams, weight = families(target)
        if fams is None:
            errors.append(f"can't read font file {p}: {weight}")
            continue
        for fam in fams:
            fam_files[fam].append((target.name, weight))
        for full in full_names(target) - fams:
            full_of[full] = (target.name, sorted(fams))
    shipped = defaultdict(list)  # family -> unregistered font files in the HUD
    reg_files = {(hud / p).resolve() for p in registered} | {(hud / p.lower()).resolve() for p in registered}
    for x in sorted(hud.rglob("*")):
        if x.suffix.lower() in (".ttf", ".otf") and x.resolve() not in reg_files and ".git" not in x.parts:
            fams, _ = families(x)
            for fam in fams or ():
                shipped[fam].append(str(x.relative_to(hud)))
    for name, uses in sorted(fonts_used.items()):
        if name not in fam_files and name in shipped:
            errors.append(f"\"{name}\" is used ({len(uses)} blocks) and the HUD ships {shipped[name][0]}, but no "
                          f"CustomFontFiles entry registers it")
            continue
        if name not in fam_files and name in full_of:
            errors.append(f"\"{name}\" is the full name of {full_of[name][0]}, not a family: Linux falls back. Use "
                          f"[$WINDOWS] for it and [$LINUX] with one of {full_of[name][1]} ({len(uses)} blocks, e.g. "
                          f"{sorted(uses)[0][1]})")
            continue
        if name not in fam_files:
            notes.append(f"not a family of any HUD font file (fine if the game or system has it): \"{name}\" "
                         f"({len(uses)} blocks, e.g. {sorted(uses)[0][1]})")
            continue
        files = sorted(set(fam_files[name]))
        if len(files) > 1:
            weights = defaultdict(int)
            for w, _ in uses:
                weights[w] += 1
            notes.append(f"\"{name}\" is a family of {len(files)} files {files}: Linux picks by weight; blocks ask "
                         f"for {dict(sorted(weights.items()))}")
    for e in errors:
        print("ERROR", e)
    for n in notes:
        print("note ", n)
    print(f"{len(registered)} font files, {len(fonts_used)} Linux font names, {len(errors)} errors")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
