# HUD basics

## Folder layout

```
tf/custom/<hud>/
  info.vdf                     "<hud>" { "ui_version" "3" }   (marks the folder as a HUD)
  resource/
    clientscheme.res           colors, fonts, borders for the HUD and TF2 menus
    sourcescheme.res           the same for engine dialogs: options, server browser, console
    chatscheme.res             chat box scheme
    chat_english.txt           localization overrides and new tokens (UTF-16LE with BOM)
    gamemenu.res               main menu buttons (old-style, still read)
    ui/*.res                   one file per panel: hudplayerhealth.res, mainmenuoverride.res, ...
    ui/econ/*.res              store, loadout, item panels
    optionssub*.res            options window tabs
  servers/*.res                server browser layouts (copies of platform/servers/ in platform_misc_dir.vpk)
  scripts/
    hudlayout.res              placement of every HUD element; also overrides other elements by name
    hudanimations_manifest.txt list of animation files
    hudanimations_*.txt        animation events
    mod_textures.txt           sprite icons
    kb_act.lst                 the Options > Keyboard action list
  materials/vgui/...           images for ImagePanel ("image" is relative to materials/vgui/)
  cfg/                         HUD scripts, run with exec; valve.rc here runs at startup
  shaders/fxc/                 compiled screenspace shaders (.vcs)
  sound/, particles/           optional overrides
```

- All `tf/custom/*` folders are merged over `tf/`. When two provide the same file, the one first in alphabetical order wins.
- Files the HUD writes at runtime go in `tf/cfg/<hud>/`, not the HUD folder (`base-log.md`).

## KeyValues syntax

```
#base "other.res"              // outside every block, normally at the top
"RootName"                     // ignored when the file is #base'd
{
    "PanelName"
    {
        "ControlName"   "CExLabel"
        "xpos"          "c-50"
        "visible"       "1"   [$WIN32]   // conditional: $WIN32 $WINDOWS $OSX $LINUX $POSIX $X360
        "visible"       "0"   [!$WIN32]
    }
}
```

- Quotes are optional around a token without spaces. `{` and `}` end a token, so `a{b{c 1}}` parses.
- Keys are case-insensitive. `//` starts a comment.
- A repeated key: the first value counts (conditional lines that fail are skipped).

**Keep generated files small.** `hud_reloadscheme` rereads every `.res`, and a `#base` log menu reloads on every click. Use tab indents, one tab between key and value, and leave out keys at their default (`visible` 1, `enabled` 1, `mouseinputenabled` 1, `zpos` 0) and `fieldName`, which isn't read. Keep `xpos` and `ypos`: a missing one keeps the old position instead of resetting it. On a 9,000-panel menu this cut the file from 11.9 MB to 3.9 MB.

## Sizes, positions and scaling

Units are in a 480-tall space: `px = floor(value * screenHeight / 480)`. Width uses the same factor, so wider screens have more units across.

| `xpos`/`ypos` | Meaning |
| --- | --- |
| `20` | 20 units from the parent's left/top |
| `r20` | the panel's left/top edge 20 units from the right/bottom edge |
| `c-50` | 50 units left of the centre |
| `cs-0.5` | centre plus a fraction of the panel's own size: `cs-0.5` centres it |
| `rs1` | right edge minus 1 × own size: flush right. `rs1-5` adds a 5-unit gap |
| `s0.5`, `p0.5` | fraction of own size / parent size |
| `"100-23"` | `+` or `-` between terms |

| `wide`/`tall` | Meaning |
| --- | --- |
| `100` | 100 units |
| `f0`, `f10` | full parent size; full minus 10 |
| `p0.5` | fraction of the parent |
| `o1` | the other axis × 1 (square: `"tall" "40" "wide" "o1"`) |

- `"proportionaltoparent" "1"` makes `f`, `p`, `r` and `c` use the parent's size instead of the screen's. Almost every nested panel wants it.
- **Repeated parts can come out a pixel different**, because each size and position is truncated separately (ten tiles with a 2-unit bottom strip came out 5 or 6 px thick at 1440p). To keep them identical, give each part a fixed-size container and size everything inside relative to it (`"ypos" "rs1"`, `"wide" "f0"`, `"tall" "p0.0667"`). To fill a strip exactly, clip an oversized child with a strip-sized panel, the child centred (`"ypos" "cs-0.5"`).
- `zpos`: draw order among siblings, higher on top.
- **Pinning:** `pin_to_sibling`, `pin_corner_to_sibling` and `pin_to_sibling_corner` (`PIN_TOPLEFT`, `PIN_TOPRIGHT`, `PIN_BOTTOMLEFT`, `PIN_BOTTOMRIGHT`, `PIN_CENTER_TOP`, `PIN_CENTER_RIGHT`, `PIN_CENTER_BOTTOM`, `PIN_CENTER_LEFT`). Your corner goes on the sibling's corner. Then `xpos`/`ypos` push _away from that corner_: positive moves right/down from a right/bottom corner, left/up from a left/top one. Chains of pinned panels make lists that keep their spacing.
- `cl_hud_minmode 1` makes the game read `<key>_minmode` versions of keys where they exist (`xpos_minmode`).

## Schemes

`clientscheme.res` (HUD, TF2 menus) and `sourcescheme.res` (engine dialogs) share one layout. Changes need a restart. `#base` works in them, so a logged file can pick fonts and colors, applied at the next restart.

```
Scheme
{
    Colors          { "Name" "255 255 255 255" }
    BaseSettings    { "Button.BgColor" "Name" ... }   // control defaults, by Control.Key
    Fonts           { "FontName" { "1" { "name" "TF2 Build" "tall" "24" "weight" "500" "antialias" "1" "yres" "1 10000" } } }
    Borders         { "BorderName" { ... } }
    CustomFontFiles { "1" { "font" "resource/fonts/x.ttf" "name" "X" } }
}
```

- Colors are `"R G B A"` and everything else refers to them by name. **A named color is the only way to set a color from a logged file**, since logged values can't contain spaces.
- Font keys: `name` (the family name inside the font file, not the file name), `tall`, `weight`, `antialias`, `additive`, `outline`, `dropshadow`, `blur`, `scanlines`, `italic`, `underline`, `symbol`, `custom`, `yres "min max"` (picks the entry for the screen height), `range`.
- `CustomFontFiles` loads `.ttf`/`.otf` files. On Linux they load only if the HUD follows "Fonts on Linux" below.
- **Flat colors draw darker than their values; textures draw exactly.** Fills, border lines and text are treated as gamma 2.2 and shown with the sRGB curve, so dark colors lose up to 6 levels (`31 32 27` shows as `25 26 20`). Mid and bright colors move about 1. To show color `c` (0–255), set `255 × decode(c / 255)^(1 / 2.2)`, where `decode(v) = ((v + 0.055) / 1.055)^2.4`, or `v / 12.92` below 0.04045. So `31 32 27` needs `36 37 33`. Use this when matching a mockup or a texture.
- **Translucent colors blend in linear light.** A light tint over a dark background shows more than in a browser, and a dark shadow over a light one less (black at 50% over white gives `187`, not `128`). Prefer opaque colors worked out over the known background.
- **Icon fonts:** a label centres a glyph by its advance width, not its ink. If icons don't line up, make a copy of the font with fontTools: give each icon the same advance, centre its ink both ways, set sane ascent and descent, and load it under a new family name.

### Fonts on Linux

Checked in TF2 on Linux, by tracing which font files the game hands to fontconfig and by drawing a label per font name. None of these failures logs an error: the text just draws in another font. **After any font change, run `python scripts/check_fonts.py <hud root>`** (needs `pip install fonttools`). It finds all of them from any OS, so the HUD doesn't need testing on Linux.

- **Font file paths must be all lowercase.** The game looks a `CustomFontFiles` path up in lowercase first. A file with capitals in its name is still found and read, but never reaches fontconfig. Keep folder names lowercase too. Lowercase names work on Windows as well.
- **`name` must be a family name: name ID 16 or 1** (`fc-scan --format '%{family}\n' x.ttf`, or fontTools). The full name (ID 4, such as `Chivo Mono Regular`) doesn't match on Linux. To keep a full name for Windows, give each system its own key: `"name" "Chivo Mono Regular" [$WINDOWS]`, then `"name" "Chivo Mono" [$LINUX]`. The `[$LINUX]` key works in `Fonts` blocks. In `CustomFontFiles` entries it does no harm, but whether that entry's `name` matters on Linux is _untested_.
- **When several files share a family, `weight` picks the file.** IBM Plex Sans Condensed's Regular, Medium and Bold files all have the family `IBM Plex Sans Condensed`: weight 0–400 gave Regular, 500 Medium and 700 Bold. So a block that picks the Bold file on Windows by a full name (`IBM Plex Sans Condensed Bold`) draws Regular on Linux, unless it also sets `"weight" "700" [$LINUX]` above its own `weight`. The first key that applies wins, and Windows skips the `[$LINUX]` one. A file's own unique ID 1 family (`IBM Plex Sans Condensed Medium`, `Roboto Black`) picks that file at any weight.
- **Register every font file the HUD uses, even fonts Windows has** (Marlett, for example). Linux only has the game's own fonts, the substitutes in `platform/resource/linux_fonts/` (DejaVu Sans, Liberation Sans and Mono, Fira Sans) and whatever the user installed.
- **A missing font falls back to a loaded font of the nearest weight**, which can look plausible: a missing Medium face drew as another HUD font's Medium. To spot a fallback on Linux, compare against a label whose font `name` doesn't exist.
- A font that works on a Linux dev machine may be coming from `~/.local/share/fonts`, not from the HUD. Test with a font that isn't installed, or run the checker.

### Borders

- **Line borders:** `Left`/`Right`/`Top`/`Bottom` blocks of `"1" { "color" "Name" "offset" "0 0" }`, plus `inset` and `backgroundtype`. Line `"1"` is at the panel's edge, `"2"` next to it, and so on. `offset` trims the line's ends.
- **Image borders:** `bordertype "scalable_image"`, with `image`, `src_corner_width/height`, `draw_corner_width/height` and `color`.

**Each line is one unit thick, truncated to whole pixels**, and each next line starts 1 px further in, drawn over the one before. `N` lines measure `trunc(height / 480) + N - 1` px:

| Screen height | 1 line | 2 lines | 3 lines |
| --- | --- | --- | --- |
| 720, 768, 900 | 1 px | 2 px | 3 px |
| 1080, 1200 | 2 px | 3 px | 4 px |
| 1440 | 3 px | 4 px | 5 px |

- The thinnest line is one unit (2 px at 1080p), even as a second line under a `"Blank"` first one.
- A 1 px line needs something covering one of its pixels: a border on another panel above it, a clipping parent, a texture or a glyph. A border with `"1" Edge, "2" Highlight` shows a 1 px edge over a one-unit highlight.
- Design multi-line borders in lines, not pixels: two lines are 3 px at 1080p and 4 px at 1440p.
- A line border covers the outer unit of whatever is under it, such as a highlight along the panel's edge.
- **A panel's border paints after its children** (only an image border with `paintfirst 1` paints first). So `border_armed` draws over a `CExImageButton`'s hover image, while the button's text, painted before its children, is under that image.
- For an edge of exact thickness in units, use a filled panel instead: an `EditablePanel` with `"paintbackground" "1"`, `"bgcolor_override"` and `"tall" "1"`, kept outside the content it borders.

`scalable_image` borders are nine-sliced:

- `src_corner_*` is the corner size in image pixels. `draw_corner_*` is the corner size on screen, in units (truncated: 4 units draw 6, 7, 9, 10 and 12 px at 720p, 900p, 1080p, 1200p and 1440p).
- Edges stretch the strips between corners. The centre stretches the middle.
- `color` tints the image. Use `"255 255 255 255"` to keep its colors.

Uses:

- **A band that scales**, such as a 2-unit hover strip along the bottom: draw it in the image's bottom row of pieces, set its thickness with `draw_corner_height`, and use it as a button's `border_armed`.
- **Rounded corners.** TF2 can't clip children to rounded corners, so lay a panel with a `scalable_image` border over the content. Each corner of the image is the background color outside the arc plus the edge stroke along it, and the middle is transparent. With `src_corner` at half the image, the stroke continues along the sides. Draw the stroke `src_corner / draw_corner` pixels thick per unit (a 64 px corner drawn at 4 units needs a 16 px stroke for 1 unit), and redraw the image when `draw_corner` changes.
- **Soft shadows:** a blurred box image on a panel bigger than the control, behind it.

**Previewing borders:** if the user works in VS Code, suggest [tf2-sourcescheme-preview](https://github.com/itsmmarc/tf2-sourcescheme-preview). It reads `clientscheme.res` or `sourcescheme.res` and their `#base` files, and draws `scalable_image` borders as the game does at a chosen screen height. It draws lines 1 px thick, so check line borders in-game.

## hudlayout.res

`scripts/hudlayout.res` places HUD elements (`HudPlayerHealth`, `HudWeaponAmmo`, ...). Its blocks match elements by name, and their keys override the element's own `.res`, so it can also override nested panels from one place. `hud_reloadscheme` reloads it.

`MainMenuOverride` takes overrides from hudlayout too. A file `#base`d into hudlayout containing `X{MainMenuOverride{SomePanel{visible 1}}}` changes the main menu on `hud_reloadscheme`, without touching `mainmenuoverride.res`.

## Strings

- `"labelText" "#Token_Name"` looks up a localization token. A HUD adds or overrides tokens in `resource/chat_english.txt` (UTF-16LE with BOM, no `#` in the names): `"lang" { "Language" "English" "Tokens" { "mh_reset_text" "All your settings will be lost!" } }`. Restart to apply.
- Tokens are how a logged file sets text with spaces: `labelText #mh_reset_text`.
- **Keep the stock strings from `hl2/resource/chat_english.txt`.** The HUD's file replaces it rather than merging. Each language has its own file (`chat_german.txt`, ...).
- Stock text from other files can be overridden here too (`tf/resource/tf_english.txt`, `hl2/resource/gameui_english.txt`, ...). `GameUI_*`, `PropertyDialog_*`, `Valve_*` and `TF_*` work. `ServerBrowser_*` and `Console_*` are ignored. Other groups are _untested_.
- The server browser's layouts do load from the HUD (`servers/*.res`): `dialogserverbrowser.res`, `internetgamespage_filters.res` (Internet tab) and `customgamespage_filters.res` (the other tabs). The popup dialogs in that folder are _untested_. The console has no layout file, so only `sourcescheme.res` changes it.
- `%variable%` in a label is filled by the element's code (`%playername%`, `%ammo%`). Only names that element sets work.

## Images

- `ImagePanel` `"image"` is a path under `materials/vgui/` to a `.vmt`, without extension. `../` reaches other folders: `"image" "../speedo/h_sol/d_l"`.
- A typical UI VMT:

```
"UnlitGeneric"
{
    "$basetexture" "vgui/replay/thumbnails/mh/logo"
    "$translucent" "1"
    "$vertexcolor" "1"
    "$vertexalpha" "1"
    "$no_fullbright" "1"
    "$ignorez" "1"
}
```

- `tileImage 1` repeats the texture at its own pixel size, so it doesn't scale with resolution. `scaleImage 1` stretches it to the panel.
- **Format:** power-of-two sizes. **DXT5 with alpha, DXT1 without**, unless the user wants another format or it bands. DXT works in 4 × 4 blocks (sizes must be multiples of 4) holding two 5:6:5 colors, so exact colors shift slightly and blocks mixing several colors lose some. DXT1's 1-bit alpha is only for cut-outs.
- **Check UI textures for banding before compressing.** Dark, subtle gradients band and shift hue, and 1 px lines and anti-aliased corners go blocky. Encode, compare with the original, and keep visibly changed ones uncompressed: `BGR888` (format 3) without alpha, `BGRA8888` (format 12) with it, plus the `EIGHTBITALPHA` flag only with alpha. A texture that only changes in one direction can be 4 texels across the other.

### sv_pure

On `sv_pure` servers (Valve's casual servers), `materials/` only loads from Valve's signed VPKs, except two folders the engine exempts: `materials/vgui/replay/thumbnails/` and `materials/vgui/logos/`.

- **Every HUD `.vtf` goes in one of those folders**, in the HUD's own subfolder (`vgui/logos/mh/`) so it can't clash with other mods or sprays (`logos/` holds sprays; it's 11 characters shorter, which helps path limits). A `.vtf` anywhere else draws as the pink-and-black missing texture on the server, and on the menu while connected. Preloading it doesn't help.
- **A `.vmt` can live anywhere under `materials/`** if its `$basetexture` is in an exempt folder _and_ it was loaded before joining. A VMT in an exempt folder always works. One outside them must be built at startup, by a `hudlayout.res` panel or a preload panel in `mainmenuoverride.res`. Once loaded, it survives later `hud_reloadscheme`s on the server. Preload every such VMT that isn't in a hudlayout panel, including images on the scoreboard and menus and _every_ image a logged option can swap in. Preload panels apply after a restart:

  ```
  "MH_Preload"                   // in mainmenuoverride.res
  {
      "ControlName"   "EditablePanel"
      "wide"          "0"
      "tall"          "0"
      "d_l" { "ControlName" "ImagePanel" "xpos" "9999" "image" "../speedo/time/d_l" }
  }
  ```

  If a VMT works offline but not on casual servers, check the preload first.
- A stock texture the HUD overrides (`materials/hud/...`) can't be exempt. Override the stock VMT, or add a new one, pointing at a texture in an exempt folder.
