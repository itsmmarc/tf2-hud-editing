# Recipes

## Add a new menu option end to end

Example: "pipe timer position: off / center / left", default off.

1. **Variants.** One HUD file per non-default value, holding only the keys that change: `resource/ui/custom/pipetimer/center.res`, `.../left.res`.
2. **Hook.** If the target file holds content, move it to `<name>_base.res` and make the original a wrapper of `#base` lines. Add `#base "../../../../cfg/<hud>/<prefix>pt_pos.txt"` above the `_base.res` line (count `../` from that file's folder to `tf/`).
3. **Aliases**, in the option group's cfg exec'd at startup:
   ```
   alias mh_pt_pos_clear  "sixense_clear_bindings; sixense_write_bindings myhud/mh_pt_pos.txt"
   alias mh_pt_pos_log    "con_logfile cfg/myhud/mh_pt_pos.txt"
   alias mh_pt_pos_off    "mh_pt_pos_clear"
   alias mh_pt_pos_center "mh_pt_pos_clear; mh_pt_pos_log; echo #base; echo ../../custom/myhud/resource/ui/custom/pipetimer/center.res; mh_unlog"
   ```
4. **Menu display.** A radio group or dropdown (`custom-controls.md`) with its own logged display file, listed in `mh_state.res`. Each option runs `engine mh_pt_pos_center; mh_rpt_center; hud_reloadscheme`.
5. **Presets and reset.** Add the `_off` alias to the HUD's reset alias and to any preset.
6. **Test** (or ask the user to): pick each value, reload, restart the game, and confirm both the choice and its menu display survived. Then delete `tf/cfg/<hud>/` and confirm the default comes back.

## Add a menu page

1. Add a hidden `EditablePanel` page (`"visible" "0"`) next to the others.
2. Add a nav button and a `mh_go_<page>` alias that writes the page file (`custom-controls.md`, "Multi-page layout").
3. Give tabs or sub-pages inside the page their own logged file.

## Add a tab to the options window

TF2's unused haptics page can become the HUD's own tab. Working example: "Options window tab" in `examples.md`.

1. **Show the tab:** run `hap_HasDevice 1` from a startup script on every launch, before the options window opens (it defaults to `0` and isn't archived). It's `FCVAR_USERINFO`, so it's sent to servers; gameplay code checks for a real device instead.
2. **Replace the page** with `resource/optionssubhaptics.res`. Keep new panels inside the stock area (about 490 × 310).
3. **Hide the stock controls.** Code creates these 29; give each a block with `visible 0`, `enabled 0` and an off-screen position, or it can show: `ForceMasterPreLabel`, `ForceMasterSlider`, `ForceRecoilPreLabel`, `ForceRecoilSlider`, `ForceDamagePreLabel`, `ForceDamageSlider`, `ForceMovementPreLabel`, `ForceMovementSlider`, `PlayerBoxPreLabel`, `PlayerScalePreLabel`, `PlayerBoxScaleSlider`, `PlayerBoxVisual`, `PlayerStiffnessPreLabel`, `PlayerStiffnessSlider`, `PlayerTurnPreLabel`, `PlayerTurnSlider`, `PlayerAimPreLabel`, `PlayerAimSlider`, `VehicleBoxPreLabel`, `VehicleScalePreLabel`, `VehicleBoxScaleSlider`, `VehicleBoxVisual`, `VehicleStiffnessPreLabel`, `VehicleStiffnessSlider`, `VehicleTurnPreLabel`, `VehicleTurnSlider`, `VehicleAimPreLabel`, `VehicleAimSlider`, `Defaults`.
4. **Plain vgui controls only** (`GameUI.dll` creates the page; see `elements.md`). The page uses `SourceScheme`, so make sure it has the fonts, colors and borders you use.
5. **No console commands.** The right `actionsignallevel` isn't known, and too high crashes the game. `url https://...` is safe (`Button` handles it). `CvarToggleCheckButton` with `"command" "ApplyChanges"` and `CCvarSlider` change cvars without commands.
6. **Saved state with `#base`:** make `optionssubhaptics.res` a wrapper with `#base "../../../cfg/<hud>/<file>.txt"` then the `_base.res`. Write the file from a main menu button.
7. **Rename the tab:** set `GameUI_Haptics_TabTitle` (stock: "Falcon") in `resource/chat_english.txt`.
8. **Restart to see changes.** `GameUI.dll` has its own `.res` cache that no reload clears.

## A #base or logged option doesn't apply

Check in this order:

1. **Was it written?** Open `tf/cfg/<hud>/<file>.txt`.
   - Empty: the alias didn't log. Check the `con_logfile` path starts with `cfg/`, that `tf/cfg/<hud>/` exists, and that nothing ran `mh_unlog` early. Over RCON, see `live-preview.md`.
   - Extra lines: something printed while logging. Move reloads and other commands after the unlog.
   - Words or braces out of order: one `echo` per word and opening brace.
2. **Is the path right?** Count `../` from the folder of the file with the `#base` line to `tf/`. From a logged file, count from `tf/cfg/<hud>/` (`../../custom/<hud>/...`). On Linux every folder on the way must exist (`vmt.md`). Check the HUD folder name in the path.
3. **Is it too long?** Long install paths and deep chains pass the path limit. Shorten names or flatten the chain.
4. **Is it outranked?** The file's own keys and earlier `#base` lines win. The logged file must come before the defaults.
5. **Do names match?** Every block name and the nesting must match the target's real hierarchy.
6. **Was it reloaded right?** SKILL.md, "Reloading".
7. **`developer 1`** prints `KeyValues::ParseIncludedKeys: Couldn't load included keyvalue file <path>` with the joined path when the file is read (for `mainmenuoverride.res`, use the full reload). Over RCON, developer messages don't come back: log them with `con_logfile`.

## A button does nothing

1. `actionsignallevel` doesn't reach the panel that runs `engine` commands. Count the parents up to `MainMenuOverride` (or the dialog) and set it exactly. Never raise it "to be safe": too high crashes the game.
2. A label or image above it has mouse input on. Set `mouseinputenabled 0`.
3. It's behind another panel (`zpos`), outside its parent's bounds (children are clipped), or `enabled 0`.
4. The alias doesn't exist: run it in the console. Aliases must be defined at startup.
5. It's a `RadioButton`, which never runs its `command`. Put a `CExButton` over it.

## Change a stock HUD element

1. Copy the stock file from the user's game (`tf2_misc_dir.vpk`, `resource/ui/...`) or a reference HUD to the same path in the HUD.
2. Keep every panel name the code expects. Code-created panels can be moved, recolored or hidden, not removed or renamed.
3. Place the element in `scripts/hudlayout.res`. Its internals go in its own `.res`.

## Move textures to another folder

1. **Destination:** the HUD's own subfolder of an `sv_pure`-exempt folder (`hud-basics.md`, "sv_pure"), keeping the structure below it. If the user names only the shared folder (`vgui/logos/`), suggest a HUD subfolder before moving anything. Check the new paths aren't already used in the HUD, loose in `tf/materials/`, in other `tf/custom/` folders or in VPKs.
2. **Find every reference first:** all the HUD's VMTs, plus files that log or `#base` texture paths and scripts that generate textures. Ignore case, match `/` and `\`, with or without `.vtf`, in every texture key (`$basetexture`, `$detail`, `$normalmap`, ...), fallback blocks included.
3. **Move only the `.vtf` files** unless the user wants VMTs moved too. Moving a VMT can break `.res` `image` paths, `mod_textures.txt`, `mat_reloadmaterial` lines, logged paths and relative `#base` paths in and to it.
4. **Stock overrides:** a `.vtf` only overrides a stock texture at its original path. If you move one, override the stock VMTs that use it to point to the new path.
5. **Update the texture paths.** Leave paths to VMTs alone.
6. **Check:** every updated path matches an existing `.vtf`, and the only references left to the old folder are to files still there.
7. **Restart and test** (or ask the user to), on an `sv_pure` server too if the HUD needs it.

## Add a font

1. Add the file under `resource/fonts/` (or the HUD's font folder) **with an all-lowercase file name**, and list it in `CustomFontFiles`.
2. Add a `Fonts` entry with the font's _family name_ (name ID 16 or 1, checked inside the file), `yres "1 10000"` and a `tall`. If Windows needs the full name, add a `[$LINUX]` family name after it. If the family covers several of the HUD's files, set a `weight` that picks the right one, with a `[$LINUX]` weight if needed (`hud-basics.md`, "Fonts on Linux").
3. Run `python scripts/check_fonts.py <hud root>`. Fix every `ERROR`, and read the weights it lists for families with several files.
4. Restart the game.
5. For a font option, `#base` a logged file into `clientscheme.res` pointing at a font-definition variant, and tell the user it applies after a restart.

## Add a color option

1. Give the element a named color (`fgcolor_override "mh_PipeColor"`), defined in the scheme and set in the `_base.res`, not the wrapper.
2. Each choice is a variant setting that panel to another existing scheme color (`X { Panel { fgcolor_override mh_Red } }`), so no restart is needed.
3. For materials, use a VMT variant with `$color` (`vmt.md`).
