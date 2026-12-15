# #base and #base log

`#base` pulls keys from another file. "#base log" writes that other file from the console at runtime: `sixense_write_bindings` empties it, `con_logfile` sends console output to it, and `echo` writes the content. The HUD's static files `#base` the logged files, so a button can change any layout, color, menu page or material, and the choice survives restarts.

The examples use prefix `mh_` and HUD folder `myhud`. Use the HUD's own.

## How #base merges

```
"#base" "a.res"
"#base" "b.res"
"Root" { "Panel" { "xpos" "10" } }
```

- **Priority:** the file's own keys win, then `a.res`, then `b.res`. A key or block already present is kept, and anything new is added. A base's own bases rank straight after it.
- **Root names are ignored.** In `X{Panel{visible 1}}`, `X` can be any word: only its children merge.
- **Block names match whatever their case**, but copy names exactly anyway so `grep` finds every use.
- **A missing or empty base is skipped silently** (only `developer 1` prints `Couldn't load included keyvalue file`). So an empty file must mean the default: clearing a file returns to the default, and a fresh install with no files behaves the same. A wrong path fails silently too.
- `#base` lines sit outside every block, at the top.

## #base paths

Paths are appended to the folder of the file with the `#base` line, without normalizing. Count `../` up to `tf/`:

| File with the `#base` | Path to `tf/cfg/myhud/x.txt` |
| --- | --- |
| `resource/clientscheme.res` | `../../../cfg/myhud/x.txt` |
| `resource/ui/x.res` | `../../../../cfg/myhud/x.txt` |
| `resource/ui/custom/menu/x.res` | `../../../../../../cfg/myhud/x.txt` |
| `scripts/hudlayout.res` | `../../../cfg/myhud/x.txt` |
| `tf/cfg/myhud/x.txt` (a logged file pointing back into the HUD) | `../../custom/myhud/resource/ui/x.res` |

- **Nested bases join their paths.** A logged file `#base`d from `resource/ui/x.res` loads as `resource/ui/../../../../cfg/myhud/x.txt`, and its own `#base` is appended to that.
- **Joined paths over 512 characters, or about 260 on Windows, fail silently.** Keep folder and file names short, chains shallow, and files that `#base` each other close together. If an option works for some users and not others, suspect a long install path.
- **Linux resolves `..` against real folders**, so every folder the path passes through must exist from the HUD folder. Windows simplifies the path as text first, which hides a wrong count (`vmt.md`).
- VMTs count the same way (`vmt.md`).
- `../../custom/myhud/...` only resolves if the HUD folder has exactly that name, which also makes a folder-name check (`custom-controls.md`).

## Writing a file from the console

```
// in a cfg run at startup, e.g. cfg/mh_setup.cfg
con_timestamp 0                                   // otherwise every logged line starts with a timestamp
alias mh_unlog "con_logfile console.log"          // stop writing to our file

alias mh_ammo_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_ammo.txt"
alias mh_ammo_log   "con_logfile cfg/myhud/mh_ammo.txt"

alias mh_ammo_default "mh_ammo_clear"
alias mh_ammo_center  "mh_ammo_clear; mh_ammo_log; echo #base; echo ../../custom/myhud/resource/ui/custom/ammo/center.res; mh_unlog"
```

```
// resource/ui/hudammoweapons.res: a wrapper of #base lines only
"#base" "../../../../cfg/myhud/mh_ammo.txt"     // logged option, first so it wins
"#base" "hudammoweapons_base.res"               // the real default layout, last
```

**Never put content in the wrapper.** Its own keys outrank every base, so no logged option could change them.

A button runs it: `"command" "engine mh_ammo_center; hud_reloadscheme"`.

| Command | Path relative to | Notes |
| --- | --- | --- |
| `sixense_clear_bindings; sixense_write_bindings <path>` | `tf/cfg/` | Empties the file. **Only works under `tf/cfg/`.** |
| `con_logfile <path>` | `tf/` | Appends all console output until logging changes. Write it as `cfg/<hud>/...`. |
| `con_logfile console.log` | | Moves logging back to the default file. |
| `exec <hud>/<file>.txt` | `tf/cfg/` | Runs a logged file as a script. Any extension. A missing file prints an error and does nothing. |

Neither command creates folders. Create `tf/cfg/<hud>/` on first run with the demo recorder, which does, saving and restoring the user's settings around it:

```
alias mh_mkdir "host_writeconfig mh_cfg_backup.cfg full; ds_dir cfg/myhud; ds_log 0; ds_record; ds_stop; exec mh_cfg_backup.cfg"
```

### Rules for what you echo

- **Clear, log, echo, unlog, with nothing in between.** Everything printed while logging goes into the file: errors, other output, reload messages. Run reloads after `mh_unlog`. Never start a second log before the first is unlogged.
- **One word or opening brace per `echo`.** The words of one `echo` can be written out of order, and not every time, so one good result proves nothing. The console splits at `{ } ( ) ' :`, so braces are words even without spaces (`echo X{Panel{visible` is five words).
  - Write `echo X; echo {; echo Panel; echo {; echo visible; echo 1; echo }}`. Closing braces can share an `echo`, with nothing else in it.
- **Each `echo` is its own line.** Fine for KeyValues, but `exec` runs each line as a command: `echo alias; echo mh_x; echo mh_y` lists every alias, then _runs_ `mh_x` and `mh_y`. In a file you'll `exec`, log only one-word commands: the name of an alias that does the work.
- **No spaces inside a value** (quotes can't nest inside an alias). Instead:
  - Text: a token in `resource/chat_english.txt`, echoed as `echo labelText; echo #mh_reset_warning`.
  - Colors: a scheme color name (`echo fgcolor_override; echo mh_Red`).
  - VMT vectors (`"[1 0 0]"`, `"{255 0 0}"`): a small variant file and a `#base` pointer to it (`vmt.md`).
- `;` and `//` can't be echoed. Avoid `"` entirely.
- **At most 510 characters per command**, an alias definition included (name and quotes). Separate `echo`s add up: split long ones into helper aliases or use a pointer.
- **A logged label needs its `font` and `fgcolor` in a complete block that loads after the log**, or the text falls back to the `Default` font and color. See "The skeleton" in `custom-controls.md`.
- Keep names short: they count toward the path limit, and `<prefix><setting>_<value>` must fit in 31 characters.

## What to write into a logged file

| Payload | Echo | Use for |
| --- | --- | --- |
| **Pointer** (preferred) | `echo #base; echo ../../custom/myhud/path/variant.res` | Swapping whole prepared variants (layouts, color sets, VMTs). Variant files can hold anything, spaces included. |
| **Inline KeyValues** | `echo X; echo {; echo MainMenuOverride; echo {; echo Page_Two; echo {; echo visible; echo 1; echo }}}` | Small switches like one panel's visibility or one label's token. No extra file, but no spaces and harder to maintain. |
| **Script** | `echo mh_skeys_set_off` (an alias name) | Saved state for toggles and cvar settings. The alias does the work (`alias mh_skeys_set_off "alias mh_skeys_toggle mh_skeys_on"`). Define it before you `exec` the file at startup. |

Pointers and inline KeyValues are read by `#base`. Scripts are read by `exec`, at startup or from a button: in `"engine mh_x_default; exec myhud/mh_x_cur.txt; hud_reloadscheme"` the exec'd line runs before the reload. One file holds one kind.

## Naming

One file per independent setting, `tf/cfg/<hud>/<prefix><setting>.txt`, with aliases `<prefix><setting>_clear`, `_log`, and one per value (`<prefix><setting>_<value>`). Settings that share a file overwrite each other, which is only wanted for mutually exclusive things like menu pages or the open popover.

## Known problems

- An option that fails only on Linux usually has a wrong `../` count that Windows forgives (`vmt.md`). One that fails only for some users suggests a long install path.
- Logged files change only what's loaded after they're written, so apply them with a reload (SKILL.md, "Reloading").
- Deleting `tf/cfg/<hud>/` returns every option to its default, which makes it the reset for a broken config.
