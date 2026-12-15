# HUD basics

## Folder layout

```
tf/custom/<hud>/
  info.vdf                     "<hud>" { "ui_version" "3" }   (marks the folder as a HUD)
  resource/
    clientscheme.res           colors, fonts, borders for the in-game HUD and TF2 menus (restart to apply)
    sourcescheme.res           same for engine dialogs: options, server browser, console (restart to apply)
    chatscheme.res             chat box scheme (restart to apply)
    chat_english.txt           localization overrides and new tokens (UTF-16LE with BOM)
    gamemenu.res               main menu buttons (old-style, still read)
    ui/*.res                   one file per panel: hudplayerhealth.res, mainmenuoverride.res, ...
    ui/econ/*.res              store, loadout, item panels
    optionssub*.res            GameUI options tabs
  servers/*.res                server browser layouts: copies of platform/servers/ (in platform_misc_dir.vpk)
  scripts/
    hudlayout.res              placement of every HUD element; also overrides other elements by name
    hudanimations_manifest.txt list of animation files (first definition of an event wins)
    hudanimations_*.txt        animation events
    mod_textures.txt           sprite icons for the HUD
    kb_act.lst                 the Options > Keyboard action list
  materials/
    vgui/...                   images for ImagePanel ("image" is relative to materials/vgui/)
    vgui/replay/thumbnails/<hud>/... or vgui/logos/<hud>/...   custom HUD textures (see "Images")
  cfg/                         HUD scripts, run with exec; valve.rc here runs at startup
  shaders/fxc/                 compiled screenspace shaders (.vcs)
  sound/, particles/           optional overrides
```

The game merges every `tf/custom/*` folder over `tf/`. When two custom folders provide the same file, the one first in alphabetical order wins (tested in-game).

Files a HUD writes at runtime go in `tf/cfg/<hud>/`, not in the HUD folder. That's the only place `sixense_write_bindings` can empty a file (see `base-log.md`).

## KeyValues syntax

```
#base "other.res"              // must sit outside every block, normally at the top
"RootName"                      // ignored when the file is #base'd
{
    "PanelName"
    {
        "ControlName"   "CExLabel"
        "fieldName"     "PanelName"
        "xpos"          "c-50"
        "visible"       "1"   [$WIN32]   // conditional: $WIN32 $WINDOWS $OSX $LINUX $POSIX $X360
        "visible"       "0"   [!$WIN32]
    }
}
```

- Quotes are optional around a token with no spaces or special characters. `{` and `}` end a token, so `a{b{c 1}}` parses.
- Keys are case-insensitive.
- `//` starts a comment.
- When a key is repeated in one block, the first value counts (conditional lines that fail are skipped). Tested in-game. So a key added at the end of a block that already sets it does nothing.
- `#base` merges another file in (see `base-log.md` for priority and paths).

**Big generated files cost time on every reload.** `hud_reloadscheme` rereads and reapplies every `.res`, and a `#base` log menu reloads on every click. Write generated files compactly: tab indents, one tab between a key and its value, and no keys at their default (`visible` 1, `enabled` 1, `mouseinputenabled` 1, `zpos` 0, and `fieldName`, which isn't read; `properties.md`). Measured on a 9,000-panel menu: 11.9 MB to 3.9 MB, and a click from 1.15 s to 0.96 s (0.6 s of that was the rest of the HUD). Keep `xpos`/`ypos`: a missing one keeps the old position instead of resetting it.

## Sizes, positions and scaling

All values are in a 480-tall proportional space unless they use a prefix: `px = floor(value * screenHeight / 480)`. Width scales by the same factor, so wider screens just have more proportional units across (`f0` handles that).

`xpos`/`ypos`:

| Form                  | Meaning                                                                    |
| --------------------- | -------------------------------------------------------------------------- |
| `20`                  | 20 units from the parent's left/top                                        |
| `r20`                 | 20 units from the right/bottom edge (the panel's left/top edge sits there) |
| `c-50`                | 50 units left of the centre                                                |
| `cs-0.5`              | centre plus a fraction of the panel's own size: `cs-0.5` centres the panel |
| `rs1`                 | right edge minus 1 × own size: flush right. `rs1-5` adds a 5-unit gap      |
| `s0.5`, `p0.5`        | fraction of own size / parent size                                         |
| `"100-23"`, `"254+5"` | `+`/`-` between terms (current TF2 only)                                   |

`wide`/`tall`:

| Form   | Meaning                                                    |
| ------ | ---------------------------------------------------------- |
| `100`  | 100 proportional units                                     |
| `f0`   | full parent size; `f10` = full minus 10                    |
| `p0.5` | fraction of the parent                                     |
| `o1`   | the other axis times 1 (square: `"tall" "40" "wide" "o1"`) |

- `"proportionaltoparent" "1"` makes `f`, `p`, `r`, `c` use the parent's size instead of the screen. Almost every nested panel wants this.
- **Sizes are truncated to whole pixels, so repeated parts can come out a pixel different.** For example, ten tiles each with a 2-unit strip along the bottom can end up 5 or 6 px thick at 1440p, depending on how each was positioned. To keep them identical, give each repeated part a fixed-size container (`"wide" "30" "tall" "30"`). Inside it, size and place everything relative to the container: `"ypos" "rs1"`, `"wide" "f0"`, `"tall" "p0.0667"`. A child that must fill a strip exactly can be clipped by a strip-sized panel, with an oversized child centered inside (`"ypos" "cs-0.5"`).
- `zpos` sets draw order among siblings (higher on top).
- Pinning: `pin_to_sibling`, `pin_corner_to_sibling` (`PIN_TOPLEFT`, `PIN_TOPRIGHT`, `PIN_BOTTOMLEFT`, `PIN_BOTTOMRIGHT`, `PIN_CENTER_TOP`, `PIN_CENTER_RIGHT`, `PIN_CENTER_BOTTOM`, `PIN_CENTER_LEFT`) and `pin_to_sibling_corner`. Your corner goes on the sibling's corner, then xpos/ypos push the panel _away from the sibling's corner_: positive moves right/down from a right/bottom corner and left/up from a left/top one. A chain of pinned panels is the easiest way to build lists that keep their spacing.
- `cl_hud_minmode 1` makes the game read `<key>_minmode` versions of keys where a file defines them (for example `xpos_minmode`).

## Schemes

`clientscheme.res` (in-game HUD, TF2 menus) and `sourcescheme.res` (engine dialogs) share one layout:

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

- Colors are `"R G B A"`. Everything else refers to them by name. **Named colors are the way to set a color through a logged file, since a logged value can't contain spaces.**
- Font entries: `name` (the family name inside the font file, not the file name), `tall`, `weight`, `antialias`, `additive`, `outline`, `dropshadow`, `blur`, `scanlines`, `italic`, `underline`, `symbol`, `custom`, `yres "min max"` (picks the entry for the screen height), `range`. `tall` scales with screen height when the font is used proportionally.
- `CustomFontFiles` loads `.ttf`/`.otf` files. On Linux, users may need to install the fonts system-wide.
- **TF2 draws flat colors darker than their values.** A fill (`bgcolor_override`), a border line or text color is treated as gamma 2.2 and shown with the sRGB curve, so dark colors lose up to 6 levels: `31 32 27` shows as `25 26 20` and `40 41 34` as `35 36 28`, while mid and bright colors move by about 1. Textures (`ImagePanel`, VTF faces) are drawn exactly. Measured in-game by sampling screenshots: all 20 of a HUD's swatch colors matched this prediction to within 1 level, and a retest matched it exactly at 720p to 1440p. To show a color `c` (0–255), set `255 × decode(c / 255)^(1 / 2.2)`, where `decode` is the sRGB-to-linear curve (`((v + 0.055) / 1.055)^2.4`, or `v / 12.92` below 0.04045). This matters when matching a mockup or a texture: `31 32 27` needs `36 37 33`. Translucent colors also blend in linear light, so a light tint over a dark background shows more than in a browser and a dark shadow over a light one less (black at 25%, 50% and 75% alpha over white came out `224`, `187` and `136`, where a browser gives `191`, `128` and `64`, and white at 50% over black `188` instead of `128`). Prefer opaque colors worked out over the known background.
- **Icon fonts:** a label centers a glyph by its advance width, not by its ink. Icons whose ink is off-center in the font, or a font with broken vertical metrics, can't line up. A copy of the font made with fontTools fixes it: give each icon the same advance, center its ink horizontally and vertically, and set sane ascent and descent. Load it under a new family name.
- Scheme files need a game restart.
- `#base` works in schemes too, so fonts and colors can be chosen by a logged file. They still only apply after a restart.

### Borders

There are two kinds of border:

- **Line borders:** `Left`/`Right`/`Top`/`Bottom` blocks of `"1" { "color" "Name" "offset" "0 0" }`, with `inset` and `backgroundtype`. Line `"1"` is at the panel's edge, line `"2"` is next to it, and so on. `offset` trims the line's two ends.
- **Image borders:** `bordertype "scalable_image"`, with `image`, `src_corner_width/height`, `draw_corner_width/height` and `color`.

Line border widths:

- **Each line is one unit thick, truncated to whole pixels**, and each next line starts 1 px further in and is drawn over the one before. So `N` lines measure `trunc(height / 480) + N - 1` px:

  | Screen height | 1 line | 2 lines | 3 lines |
  | ------------- | ------ | ------- | ------- |
  | 720, 768, 900 | 1 px   | 2 px    | 3 px    |
  | 1080, 1200    | 2 px   | 3 px    | 4 px    |
  | 1440          | 3 px   | 4 px    | 5 px    |

  Measured in-game at each height (2026-12). So:
  - The thinnest line a border can draw is one unit (2 px at 1080p, 3 px at 1440p), even as a second line under a `"Blank"` first one.
  - A 1 px line needs something to cover one of its pixels: a second border on another panel above it (a key's edge drawn above its highlight: edge `"1"` on top, highlight as line `"2"` of a border below, so the edge covers its first pixel), a parent panel that clips it, a texture or a font glyph. A single border with an edge and a highlight (`"1" Edge`, `"2" Highlight`) shows a 1 px edge and a one-unit highlight.
  - Design multi-line borders in lines, not pixels: a border written as "2 px" with two lines comes out 3 px at 1080p and 4 px at 1440p.
  - A line border draws over the outer pixels of whatever is under it, so a lamp or highlight along a panel's edge loses one unit (2 px at 1080p, 3 px at 1440p) to a one-line edge on top.

**A panel's border is painted after its children** (`Panel::PaintTraverse` in the SDK; only an image border with `paintfirst 1` paints first, see `properties.md`), so a button's `border_armed` lines draw over a `CExImageButton`'s hover image (`SubImage` is a child), while the button's own text, painted before its children, is covered by the image (both tested in-game).

For an edge with an exact thickness in units, use a filled panel instead: an `EditablePanel` with `"paintbackground" "1"`, `"bgcolor_override"`, and a size in units (`"tall" "1"`). Keep it out of the area of the content it borders, so it can't cover it.

`scalable_image` borders scale. The image is cut into nine pieces:

- `src_corner_*` is the corner size in the image's pixels.
- `draw_corner_*` is the corner size on screen, in proportional units, so it scales with the resolution, truncated to whole pixels (4 units drew 6, 7, 9, 10 and 12 px at 720p, 900p, 1080p, 1200p and 1440p).
- The edges stretch the strips between the corners, and the center stretches the middle.
- `color` tints the image. Use `"255 255 255 255"` to keep the image's own colors.

Uses:

- **A band that scales**, such as a hover strip 2 units thick along the bottom. Draw it in the image's bottom row of pieces, and set the band's thickness with `draw_corner_height`. Give it as `border_armed` on a button.
- **Rounded corners.** TF2 can't clip a panel's children to rounded corners, so lay a panel over the content with a `scalable_image` border:
  - Each corner of the image is the background color outside the arc, plus the edge stroke along it. The middle is transparent.
  - If `src_corner` is half the image, the edge pieces sample where the corners meet, so the stroke continues along the sides.
  - Draw the stroke `src_corner / draw_corner` pixels thick for 1 unit. For example, a 64 px corner drawn at 4 units needs a 16 px stroke.
  - Redraw the image whenever `draw_corner` changes.
- **Soft shadows:** a blurred box as the image, on a panel bigger than the control and behind it.

**Previewing borders:** [tf2-sourcescheme-preview](https://github.com/itsmmarc/tf2-sourcescheme-preview) is a VS Code extension with a border preview. It reads a HUD's `clientscheme.res` or `sourcescheme.res` and the files they `#base`.

- Open it from the square icon in the editor title bar, from the **Preview · Armed · Selected** links above a border definition, or with **TF2: Open Border Preview**.
- Set **Screen Height** to the user's resolution.
- **Size** takes HUD units, and **Button borders** shows a button's default, armed and selected borders.
- It draws `scalable_image` borders the way the game does, using the HUD's own images. Check them there before asking for an in-game test.
- It still draws border lines 1 px thick, so check line borders in-game.
- Its main preview draws mock server-browser, options and console dialogs from `sourcescheme.res`.

## hudlayout.res

`scripts/hudlayout.res` places HUD elements (`HudPlayerHealth`, `HudWeaponAmmo`, `CHudAccountPanel`, ...). Its blocks are matched to elements by name, and its keys override the element's own `.res` values, so it also works as a central place to override nested panels. It's reloaded by `hud_reloadscheme`.

`MainMenuOverride` (the main menu) also takes overrides from hudlayout. Advanced HUDs use this to show and hide menu panels from logged files: a file `#base`d into hudlayout containing `X{MainMenuOverride{SomePanel{visible 1}}}` changes the main menu after `hud_reloadscheme`, without rewriting `mainmenuoverride.res`.

## Strings

- `"labelText" "#Token_Name"` looks the token up in the localization files. A HUD overrides or adds tokens in `resource/chat_english.txt` (UTF-16LE with BOM, no `#` in the token names), shaped `"lang" { "Language" "English" "Tokens" { "mh_reset_text" "All your settings will be lost!" } }`.
- Custom tokens are how a logged file sets text containing spaces: write `labelText #mh_reset_text` (no quotes needed).
- **This includes stock text from other files**, such as `tf/resource/tf_english.txt` and `gameui_english.txt`. Some of these files are in `hl2/resource/` instead of `tf/resource/`. For example, `"GameUI_Haptics_TabTitle" "Falcon"` is in `hl2/resource/gameui_english.txt`.
- `GameUI_*`, `PropertyDialog_*`, `Valve_*` and `TF_*` overrides work. TF2 ignores a HUD's `ServerBrowser_*` and `Console_*` (both user-tested; see [tf2-sourcescheme-preview](https://github.com/itsmmarc/tf2-sourcescheme-preview)). The cause isn't known, and it doesn't depend on the source file: `PropertyDialog_*` and `Console_Submit` are both in `vgui_english`. Test other groups in-game. The server browser's *layouts* do load from a HUD, though: TF2 reads `servers/*.res` from the HUD root, so a HUD can move and resize its controls, just not change their strings. User-tested: `dialogserverbrowser.res` (the window), and the Internet tab showed the labels of `internetgamespage_filters.res`, and Favorites, History, Spectate, LAN and Friends showed those of `customgamespage_filters.res`. The popup dialogs (`dialoggameinfo*.res`, `dialogaddserver.res`, ...) are in the same folder but weren't checked. The console has no layout file (`CConsolePanel::PerformLayout` in `vgui_controls/consoledialog.cpp` places everything), so only `sourcescheme.res` changes it.
- **Keep the stock strings from `hl2/resource/chat_english.txt`.** In the SDK, `hud_basechat.cpp` loads `resource/chat_%language%.txt` without the option to include other copies, so the HUD's file replaces it. Each language has its own file (`chat_german.txt`, ...).
- Restart the game after changing this file. For a full example, see `examples.md`.
- `%variable%` in a label is filled by the game's code (`%playername%`, `%ammo%`). Only names the element's code sets work.

## Images

- `ImagePanel` `"image"` is a path under `materials/vgui/` with no extension, to a `.vmt`. `../` reaches other folders: `"image" "../speedo/h_sol/d_l"`.
- A typical UI image VMT:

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

- Put HUD textures (`.vtf`) under `materials/vgui/replay/thumbnails/` or `materials/vgui/logos/` so they still load on `sv_pure` servers (Valve's official casual servers use `sv_pure`):
  - `sv_pure 1` and `2` load `pure_server_full.txt`, which marks all of `materials\...` as `trusted_source`. Textures there must come from Valve's signed VPKs, so a HUD's own `.vtf` files are refused.
  - The engine adds two exceptions of its own that a server whitelist can't take away: `materials/vgui/replay/thumbnails/...` (replay screenshots) and `materials/vgui/logos/...` (sprays). Both patterns are in the engine binary, in the whitelist's `...` syntax (`bin/engine` strings). The public whitelist files don't list them.
  - Only the `.vtf` has to be in an exempt folder. A `.vmt` anywhere under `materials/` works on casual servers as long as its `$basetexture` points into one (user-tested for both folders) *and* it was loaded before you joined: by a hudlayout panel or a main menu preload panel. A VMT outside the exempt folders that first loads on the server shows the missing texture (see `animations-and-scripts.md`, "Custom textures and sv_pure"). A `.vtf` anywhere else draws as the pink-and-black missing texture.
  - `vgui/logos/` is 11 characters shorter, which helps with path limits, but it's also where sprays go. Keep the HUD's files in their own subfolder (`vgui/logos/mh/`).
  - A HUD folder name in the texture path (`replay/thumbnails/<hud>/...`) keeps it from clashing with another mod.
- `tileImage 1` repeats the image at the texture's own pixel size, so it doesn't scale with the resolution (a 16 px texture repeated every 16 px from 720p to 1440p). A texture made for 1440p repeats more often in units at lower resolutions. `scaleImage 1` stretches it to the panel instead.
- `.vtf` textures should be power-of-two sized. **Use DXT5 for textures with alpha and DXT1 for textures without**, unless the user asks for another format or the result bands (below). Both store 4 × 4 blocks, so width and height must be multiples of 4. Each block keeps two colors at 5:6:5 bits and blends between them, so exact colors shift slightly (`31 32 27` can come out `32 32 24`), and a block that mixes more than a few colors (thin lines of different colors) loses some. DXT5 keeps a smooth alpha; DXT1's 1-bit alpha is only for cut-outs, so don't use it for soft edges.
- **Check UI textures for banding before you compress them.** Photos and icons look the same in DXT, but dark, subtle gradients (a key's face, a hover tint) band and shift hue in 5:6:5 colors, and 1-pixel lines and anti-aliased rounded corners go blocky. Encode the texture, compare it with the original, and keep the ones that change visibly uncompressed: `BGR888` (format 3) without alpha, `BGRA8888` (format 12) with it, the `EIGHTBITALPHA` flag only when there's alpha. A texture that only changes in one direction (a vertical gradient) can be 4 texels the other way, which keeps an uncompressed one small.
