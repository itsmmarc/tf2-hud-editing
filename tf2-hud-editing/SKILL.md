---
name: tf2-hud-editing
description: Edit or build Team Fortress 2 HUDs (tf/custom folders) - .res layouts, clientscheme fonts, colors and borders, hudlayout, hudanimations, main menu and options window changes, VMT materials and proxies, speedos, and in-game customization menus that save state with #base log (con_logfile, sixense). Use for any TF2 HUD or VGUI .res file, even when the user doesn't say "HUD".
---

# TF2 HUD editing

A HUD is a folder in `tf/custom/<hud>/`, marked by `info.vdf`, that overrides the game's `resource/`, `scripts/`, `materials/` and `cfg/` files. It's all KeyValues text (`.res`, `.txt`, `.vmt`) and console scripts (`.cfg`, or `.txt` run with its extension: `exec x.txt`). There's no build step: the game reads the files after a reload or a restart.

What this skill states was checked in-game or in the Source SDK 2013 code. Anything marked _untested_ wasn't. For anything not covered, read the SDK (`ValveSoftware/source-sdk-2013`: `src/vgui2/vgui_controls/`, `src/game/client/`), not forum lore. When you can't be sure how the game behaves, say so and ask the user to test it.

## Workflow

1. **Find the HUD root** (the folder with `info.vdf`) and its **command prefix**, such as `mh_`. Every alias, logged file and localization token the HUD adds starts with it. Reuse the prefix, or pick one for a new HUD.
2. **Find the block you'll change, in its file and every file it `#base`s.** `grep -n` the panel or key across the whole chain in one command, then read only the matching blocks, not whole files. A key may be set elsewhere in the chain. Check how the feature already works (a static `.res`, a logged file in `tf/cfg/<hud>/`, `scripts/hudlayout.res`, an animation, a VMT) and extend that.
3. **Open the reference** for the task (table below). List its headings with `grep -n '^#'` and read only the sections you need. Don't reread one that's already in the conversation.
4. **Edit.** Never edit the game's own files. Copy them into the HUD at the same path.
5. **Apply and check.** Use the reload from "Reloading". Preview it yourself if the live preview is set up. Otherwise give the user the command and what to look for. If a `#base` or logged option doesn't apply, follow `references/recipes.md`, "A #base or logged option doesn't apply".

## Which reference to read

| Task | Read |
| --- | --- |
| Folder layout, KeyValues syntax, positions and sizes, schemes (fonts, colors, borders), hudlayout, strings, images, textures, `sv_pure` | `references/hud-basics.md` |
| Which `ControlName` to use | `references/elements.md` |
| Which keys a control accepts (search it, don't read it all) | `references/properties.md` |
| `#base` merge rules and paths, writing files with `con_logfile`, clearing them with `sixense` | `references/base-log.md` |
| Menu controls: pages, popovers, checkboxes, radio groups, stepped sliders, dropdowns, scrolling lists, saved state, first run | `references/custom-controls.md` |
| VMT swaps, material proxies | `references/vmt.md` |
| Speedos: speed maths, digit textures, colors by range | `references/speedos.md` |
| `hudanimations`, input display, `kb_act.lst`, startup scripts, screenspace shaders | `references/animations-and-scripts.md` |
| Step-by-step: a new option, a menu page, an options window tab, moving textures, fonts, colors; debugging a `#base` or a button | `references/recipes.md` |
| A full working HUD to copy from, when a template isn't enough | `references/examples.md` |
| Previewing in the running game | `references/live-preview.md` |

## Gotchas

- **A repeated key in one block: the first value wins.** A key appended to a block that already sets it does nothing.
- **`#base` priority:** the file's own keys win, then each `#base` from top to bottom. So a file with options is a _wrapper_ holding only `#base` lines: the logged files first, the real content (`<name>_base.res`) last.
- **A missing or empty `#base` file is skipped silently**, so an empty file must mean the default.
- **`#base` paths are relative to the folder of the file with the `#base` line.** Count `../` up to `tf/` (`resource/ui/x.res` → `../../../../cfg/<hud>/x.txt`). VMTs count the same way (`vmt.md`). Nested paths are joined together and break silently when too long, so keep names short.
- **The root name of a `#base`d file is ignored.** Only the blocks inside it merge.
- **Writing a file from the console:** one word or opening brace per `echo` (`echo X; echo {; echo Panel; echo {`). Braces are words even without spaces, and the words of one `echo` can be written out of order. Only closing braces can share one (`echo }}`). Values can't contain spaces, `;` or `//`: use scheme color names and localization tokens instead. Each `echo` is its own line, so a file that will be `exec`d can only hold one-word commands (alias names). Details: `base-log.md`.
- **`sixense_clear_bindings; sixense_write_bindings <path>` only empties files under `tf/cfg/`**, so every logged file goes in `tf/cfg/<hud>/`.
- **Alias names can be at most 31 characters**, prefix included (32 or more fails with `Alias name is too long`). One command, an alias definition included, can be at most 510 characters.
- **`actionsignallevel` must be the button's exact number of parents up to `MainMenuOverride`** (or the dialog). Too low does nothing, and **too high crashes the game**. Recount whenever a button moves into or out of a container.
- **Positions and sizes are in a 480-tall space**, scaled by screen height and truncated to whole pixels. Plain numbers are offsets from the parent. The `r`, `c`, `f` and `p` forms measure the screen, unless `proportionaltoparent 1` makes them measure the parent.
- **Fonts on Linux:** a font file with capitals in its path never loads there, and a full name (`X Bold`) or a family shared by several files picks the wrong font. Neither logs an error. Use lowercase file names and family names, and run `scripts/check_fonts.py` after any font change (`hud-basics.md`, "Fonts on Linux").
- **Textures:** save as DXT5 with alpha and DXT1 without, unless the user wants another format. Check UI gradients and thin lines for banding first, and keep those uncompressed. Put the `.vtf` files in the HUD's own subfolder of `materials/vgui/replay/thumbnails/` or `materials/vgui/logos/` (such as `vgui/logos/mh/`), the only folders that load on `sv_pure` servers. Don't reorganize an existing HUD's textures unless asked. See `hud-basics.md`, "Images".

## Reloading

| Change | Apply with |
| --- | --- |
| Most `.res`, `hudlayout.res`, animations, logged `#base` files | `hud_reloadscheme` |
| Main menu, team and class menus, dialogs, a plain `CExButton`'s `border_default` | `hud_reloadscheme; toggle mat_aaquality` |
| A pause menu button that changes the pause menu | `gameui_preventescape; hud_reloadscheme; wait 10; gameui_allowescape` (below) |
| A VMT, or a `.vtf` that's already loaded | `mat_reloadmaterial <path under materials/, no extension>` (needs `sv_cheats 1`; `vmt.md`), or restart |
| `clientscheme.res`, `sourcescheme.res`, `chatscheme.res`, `chat_english.txt`, options pages (`optionssub*.res`), `info.vdf`, `valve.rc`, files new since the HUD loaded | Restart the game |

- `hud_reloadscheme` rereads the `.res` files, `hudlayout.res`, animations and `mod_textures.txt`, and reapplies settings to existing panels. It doesn't recreate panels, so panels that read their `.res` only when created (most of the main menu, the team and class menus) keep old values. It never rereads a VMT or a loaded texture.
- `toggle mat_aaquality` resets the video mode, which recreates the viewport panels, `MainMenuOverride` included, as a resolution change would. The screen flickers. It really flips the user's MSAA quality setting between 0 and 1. That's usually invisible, but say so in the HUD's notes.
- **Keeping the pause menu open:** a plain `hud_reloadscheme` from a pause menu button can close the menu. Use `alias mh_reload_keepmenu "gameui_preventescape; hud_reloadscheme; wait 10; gameui_allowescape"` in the button: `"command" "engine mh_pick_slot_3; mh_reload_keepmenu"`. It still works on servers that block `wait`.

## Live preview (optional)

`scripts/hud_preview.py` reloads the running game over RCON and saves a cropped screenshot for you to look at. It only works if the user has set it up. Use it for changes to how something looks. For wiring changes, check the files and let the user test. Before the first preview, run `python <skill dir>/scripts/hud_preview.py --check`, once per session:

- `connected`: read `references/live-preview.md` up to "Hover, scrolling and timing", then preview once per finished round of edits, not per edit.
- Anything else: work without it. Mention it only if the user asks how to share previews or is tired of sending screenshots.

## Writing style for HUD files

- Keep the HUD's indentation and key casing. Keys are case-insensitive, but consistent casing keeps `grep` working.
- Comment values that aren't obvious (`// pinned to X because ...`).
- Give every panel a block name that's unique among its siblings. Overrides find panels by block name and nesting. The game ignores `fieldName`.
