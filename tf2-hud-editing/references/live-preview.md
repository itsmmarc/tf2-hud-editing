# Live preview (optional)

`scripts/hud_preview.py` reloads the HUD in the running game over RCON, takes a screenshot, crops it and saves a PNG for you to open. Use it only when `--check` says it's set up. Otherwise give the user the reload command and ask them to check in-game. Point them to "Setting it up" only if they ask how to get previews or say they're tired of sending screenshots.

## Is it set up?

```
python <skill dir>/scripts/hud_preview.py --check
```

- `connected: Build Label ...`: use it (see "The loop").
- `no RCON password`: not set up. Don't run it again this session.
- `can't reach the game`: set up, but the game is closed or wasn't started with the preview launch options. Ask the user to start it that way, or carry on without previews. If `tf_win64.exe` is running anyway, it's the user's own copy: don't close it or start another.

Needs Python 3.8+ and Pillow. Finding `tf/` automatically and `--method window` are Windows-only. Elsewhere, set `TF2_DIR`.

## The loop

1. Edit the files.
2. Preview with the reload the change needs:
   - Most `.res`, hudlayout, animations, logged files: `hud_preview.py` (runs `hud_reloadscheme`).
   - Main menu and dialogs: `hud_preview.py --full-reload`.
   - A VMT: `hud_preview.py --no-reload --run "mat_reloadmaterial vgui/logos/mh/foo"` (needs `sv_cheats 1`).
   - Schemes, fonts, options pages, `info.vdf`, new files: ask the user to restart the game, then preview.
3. Read the printed console output first. Errors are cheaper to fix from text than from an image.
4. Open the PNG only if the text output doesn't settle it. From the second capture on, use `--diff` first, and skip the image if it says `no visible change`. Compare it with what you meant to build or the user's mockup.
5. Repeat. Show the user the result when it matches, not every step.

## Options

| Option | What it does |
| --- | --- |
| `--rect X Y W H` | Crop in `.res` units, with `xpos`/`ypos` syntax (`N`, `cN`, `rN`) and `wide`/`tall` syntax (`N`, `fN`). For nested panels, add the parents' offsets. `--pad` (default 4 units) adds a margin. |
| `--px X Y W H` | Crop in screen pixels. |
| `--max-side N` | Downscale so no side exceeds `N` px (default 1280). `--scale F` resizes by a factor. |
| `--diff` | Compare with the previous capture at the same `--out`: prints `no visible change`, or the share of changed pixels and their bounding box. |
| `--full-reload` | `hud_reloadscheme; toggle mat_aaquality`, then waits `--reload-wait` seconds (default 2). |
| `--no-reload` | Skip the reload. |
| `--run "CMDS"` | Commands to run after the reload (aliases, opening a menu, setting a cvar). Repeatable. Output goes to the game console. |
| `--query "CMDS"` | Commands whose output is printed for you (a cvar's value, whether a file `exec`s). Repeatable. |
| `--defer-frames N` | Frames to `wait` before `--run` commands (default 60), so logged files get written. |
| `--wait S` | Seconds between the last command and the capture (default 0.5). Raise it for animations. |
| `--no-capture` | Run the commands only. |
| `--out PATH` | PNG path (default `<temp>/tf2_hud_preview/latest.png`). The previous one is kept as `*.prev.png`. Use one `--out` per area you `--diff`. |
| `--method window` | Grab the visible game window instead of the `screenshot` command. Windows only, and only while the window isn't covered. |

## Saving tokens

- **Crop every capture** to the panel you changed. Full screen only for layout-wide changes.
- **Downscale** layout checks (`--max-side 800`). Keep full size for borders, 1 px offsets and text.
- **`--diff` before opening the image.** `no visible change` usually means the wrong reload, a `#base` that didn't apply, or the wrong panel.
- **One capture per round of edits.**

## Gotchas

- **Commands sent over RCON don't write log files:** their output goes back over RCON, not to `con_logfile`, so logged files come out empty. `--run` defers them with `wait` (`--defer-frames`, default 60; `wait 1` wasn't enough at the main menu). Put `hud_reloadscheme` at the end of the `--run` string with `--no-reload`, so it runs after the files are written, and raise `--wait` (2 s worked). `--query` isn't deferred: never `--query` an alias that writes a file.
- **`--full-reload` recreates the menus**, closing anything opened at runtime, panels shown by a logged file included, until the next `hud_reloadscheme`: `--full-reload --run "mh_show_thing; hud_reloadscheme"`. It also flips `mat_aaquality` every time.
- **The screenshot is at the game's resolution** (units scale by height / 480; the script prints the scale). Ask the user to keep the resolution fixed while you work.

## Hover, scrolling and timing (Windows)

- **Hover and the wheel:** move the real cursor with `ctypes`: `user32.SetForegroundWindow(hwnd)`, `SetCursorPos(x, y)` (move a pixel and back so the game notices), `mouse_event(0x800, 0, 0, -120, 0)` for one notch down. Tell the user first, since it moves their cursor. Never simulate clicks on buttons that change settings.
- **Capture hover with `--no-reload`.** After a reload with the cursor already over a button, it keeps its hover image but not its `armedFgColor_override` until the cursor leaves and returns.
- **Time a click** over RCON: send the button's commands, then an `echo`. The time until the `echo` returns covers the reload. Compare with a plain `echo` (about 20 ms) and take the median of several runs. To see one file's cost, time it again with that file emptied.

## Setting it up

For the user, once.

1. Add these launch options to TF2 (Steam > TF2 > Properties > Launch Options), or to a separate shortcut to `tf_win64.exe` so normal play is unaffected:
   ```
   -usercon +ip 127.0.0.1 +hostport 27025 +rcon_password <password> +net_start -windowed -noborder -w 1920 -h 1080
   ```
   - `-usercon ... +net_start` opens the remote console, reachable only from this computer (`+ip 127.0.0.1`). Pick any password. Nothing is injected into the game; TF2 Bot Detector works the same way.
   - `+hostport 27025` avoids port 27015, which other programs often hold (Apple Mobile Device Service). If the port is taken, RCON silently fails.
   - A fixed window size keeps captures the same size. Capturing works when the game is covered or unfocused.
2. Give the script the password in the HUD project's `.claude/settings.local.json` (not committed):
   ```json
   { "env": { "TF2_RCON_PASSWORD": "<password>" } }
   ```
   Also set `TF2_RCON_PORT` if the port changed, and `TF2_DIR` if the script can't find `tf/`.
3. Optional: add `"Bash(python *hud_preview.py*)"` to `permissions.allow` in the same file so previews don't prompt.
4. Start TF2 with the new options and run `python <skill dir>/scripts/hud_preview.py --check`.
