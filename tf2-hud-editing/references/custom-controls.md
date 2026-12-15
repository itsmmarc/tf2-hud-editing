# Custom controls with #base log

VGUI has no data binding, so HUD menus fake it. A control is a set of static panels, and small logged files decide which are visible (`base-log.md`). A click runs `engine <alias>; hud_reloadscheme`: the alias rewrites a file, and the reload redraws the menu from it.

The templates use prefix `mh_`, HUD folder `myhud`, and a menu at `MainMenuOverride > MH_Menu`. Rename all three. For the same techniques in a full HUD, see `examples.md`.

## The skeleton

The main menu (`MainMenuOverride`) gets its settings from two files at different times:

- **When it's created** (at startup or after `toggle mat_aaquality`): `mainmenuoverride.res`.
- **On `hud_reloadscheme`:** hudlayout's `MainMenuOverride` block. `mainmenuoverride.res` isn't reread.

So load the saved state and the **complete** menu from both files, with the menu's panels inside a `MainMenuOverride` block so both can share the same files:

```
// resource/ui/mainmenuoverride.res: #base lines only
"#base" "custom/menu/mh_state.res"
"#base" "custom/menu/mh_menu.res"
"#base" "mainmenuoverride_base.res"         // the stock main menu
```

```
// scripts/hudlayout.res: #base lines only
"#base" "../resource/ui/custom/menu/mh_state.res"
"#base" "../resource/ui/custom/menu/mh_menu.res"
"#base" "hudlayout_base.res"                // the stock hudlayout
```

```
// resource/ui/custom/menu/mh_state.res: every logged file, listed once
"#base" "../../../../../../cfg/myhud/mh_page.txt"     // which page is open
"#base" "../../../../../../cfg/myhud/mh_popup.txt"    // which popover is open (transient)
"#base" "../../../../../../cfg/myhud/mh_chk_a.txt"    // one file per checkbox/radio/dropdown display
```

```
// resource/ui/custom/menu/mh_menu.res: complete panels with their default values
"x"
{
    "MainMenuOverride"
    {
        "visible" "1"  "xpos" "0"  "ypos" "0"  "wide" "f0"  "tall" "480"
        "MH_Menu"
        {
            "ControlName" "EditablePanel"  "visible" "1" ...
            "Page_Home"     { "ControlName" "EditablePanel" "visible" "1" ... }
            "Page_Colors"   { "ControlName" "EditablePanel" "visible" "0" ... }
            "Popup_Confirm" { "ControlName" "EditablePanel" "visible" "0" ... }
        }
    }
}
```

**Never load partial panel blocks through hudlayout** (such as a "defaults" file with only `visible` keys). Logged files can be partial because they merge with the complete blocks. A block still incomplete after merging resets some settings:

| Missing key | Result |
| --- | --- |
| `visible` | The panel is shown, parents of the key you changed included. |
| `pin_to_sibling` | The panel is unpinned. |
| `font` (labels) | Text changes to `Default`. |
| `scaleImage` (`ImagePanel`) | The image stops scaling. |
| `fgcolor` (`CExLabel`, `CExButton`) | Text changes to the scheme's default color. |

- Logged files load first, so they change the order panels are created in. **Give overlapping siblings different `zpos` values.**
- Controls with their own state (`CheckButton`, scrolling panels) can reset when settings are reapplied. Put them in a file only `mainmenuoverride.res` loads.
- **Give every `CExButton`/`CExImageButton` with text an `fgcolor` equal to its `defaultFgColor_override`.** A reload sets the text to `fgcolor` until the button next lays out, such as on hover.

```
// cfg/mh_menu.cfg (exec'd from the startup script)
alias mh_unlog "con_logfile console.log"
alias mh_page_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_page.txt"
alias mh_page_log   "con_logfile cfg/myhud/mh_page.txt"
alias mh_popup_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_popup.txt"
alias mh_popup_log   "con_logfile cfg/myhud/mh_popup.txt"
mh_popup_clear      // popovers never survive a restart
```

## A clickable area (used by every control)

- **A visible `CExButton` or `CExImageButton`** when the button is the visual: give it `labelText`, `font`, per-state colors and borders, or `image_default`/`image_armed`.
- **An invisible `CExButton` over labels and images** when the visual is several panels (a tick and a label, a dropdown row):

```
"Click"
{
    "ControlName"           "CExButton"
    "xpos" "0"  "ypos" "0"  "zpos" "10"
    "wide" "f0" "tall" "f0"
    "proportionaltoparent"  "1"
    "labelText"             ""
    "font"                  ""
    "paintbackground"       "0"
    "paintborder"           "1"
    "border_default"        "NoBorder"
    "border_armed"          "mh_HoverBorder"     // hover outline from clientscheme Borders
    "command"               "engine mh_example; hud_reloadscheme"
    "actionsignallevel"     "4"                   // exact number of parents up to MainMenuOverride
    "sound_depressed"       "UI/buttonclick.wav"
}
```

- `actionsignallevel` must be exact (SKILL.md, "Gotchas"): too high crashes the game.
- Set `"mouseinputenabled" "0"` on labels and images above the button so they don't swallow its clicks.
- When `hud_reloadscheme` isn't enough, use `engine mh_example; hud_reloadscheme; toggle mat_aaquality`.

## Multi-page layout

One file holds the open page. Each page is an `EditablePanel` hidden by default, and a nav button hides the home page and shows its own:

```
alias mh_go_home   "mh_page_clear"     // empty file = defaults = home page
alias mh_go_colors "mh_page_clear; mh_page_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_Home; echo {; echo visible; echo 0; echo }; echo Page_Colors; echo {; echo visible; echo 1; echo }}}}; mh_unlog"
```

- Nav button: `"command" "engine mh_go_colors; mh_popup_clear; hud_reloadscheme"`. Closing popovers on page change keeps state clean.
- Highlight the current tab in the same file: add `echo Tab_Colors_Active; echo {; echo visible; echo 1; echo };` before `echo Page_Colors`.
- The page file survives restarts, so the menu reopens on the last page. Clear it at startup if that's not wanted.
- Tabs or sub-pages inside a page get their own file, so switching them doesn't close the page.

## Popover, info panel, confirm dialog

A popover is a hidden panel with a high `zpos`, opened through the shared popup file, so opening one replaces whichever was open.

```
"Popup_Confirm"
{
    "ControlName" "EditablePanel"
    "xpos" "0" "ypos" "0" "zpos" "100" "wide" "f0" "tall" "f0"
    "proportionaltoparent" "1"  "visible" "0"
    "paintbackground" "1"  "bgcolor_override" "mh_Dim"        // dims the page behind it
    "Catch"   { ...Click template, full size, zpos 0,  "command" "engine mh_popup_clear; hud_reloadscheme" }   // click outside closes
    "Box"     { "ControlName" "EditablePanel" "xpos" "cs-0.5" "ypos" "cs-0.5" "wide" "200" "tall" "90" "zpos" "1" ... }
    "Message" { "ControlName" "CExLabel" "labelText" "" "zpos" "2" "wrap" "1" ... }
    "Confirm_Reset"   { ...Click template, "visible" "0", "command" "engine mh_reset_all; mh_popup_clear; hud_reloadscheme" }
    "Confirm_Restart" { ...Click template, "visible" "0", "command" "engine mh_popup_clear; gameui_allowescape; mat_queue_mode -1; gamemenucommand RestartWithNewLanguage" }   // restarts the game
    "Cancel"  { ...Click template, "command" "engine mh_popup_clear; hud_reloadscheme" }
}
```

One dialog serves every confirmation. The opening alias picks the message (a token, for the spaces) and the confirm button:

```
// resource/chat_english.txt Tokens: "mh_msg_reset" "All your HUD settings will be lost!"
alias mh_ask_reset "mh_popup_clear; mh_popup_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Popup_Confirm; echo {; echo visible; echo 1; echo Message; echo {; echo labelText; echo #mh_msg_reset; echo }; echo Confirm_Reset; echo {; echo visible; echo 1; echo }}}}}; mh_unlog"
```

An info panel ("?" button) is the same without confirm buttons.

### One popover shared by several settings

A big popover (a 20-color picker is about 250 panels) can serve every setting that uses it:

1. Each option's button runs a placeholder alias (`engine mh_pick_red; hud_reloadscheme`). The setting's open alias redefines the placeholders first: `alias mh_sky_bind "alias mh_pick_red mh_sky_red; alias mh_pick_blue mh_sky_blue; ..."` (an unquoted one-word value is allowed inside a quoted alias).
2. The open alias logs the popover's position and visibility to the popup file, as usual.
3. The picked marker can't live in each setting's file (they'd all write the same shared panels, and the first `#base` wins). Keep it in one shared file written at open time from a **script**: picking a value also logs an alias name to `mh_sky_cur.txt` (`echo mh_picker_sel_red`), and the open button runs `engine mh_sky_bind; mh_open_sky; mh_picker_sel_blue; exec myhud/mh_sky_cur.txt; hud_reloadscheme`. The default's alias runs first, so an empty file shows the default. Clear `mh_sky_cur.txt` in the reset.

## Checkbox

If the setting is a cvar, use the built-in control:

```
"Check" { "ControlName" "CvarToggleCheckButton" "cvar_name" "r_drawviewmodel"
          "labelText" "" "wide" "22" "tall" "22" "command" "ApplyChanges" }
```

- `"command" "ApplyChanges"` makes each click set the cvar right away, in the options window (no **Apply** needed) and on the main menu. The parent gets the command too, so a stock page may apply its own settings. The checkbox follows the cvar if something else changes it.
- To make a whole row clickable, or to run other commands too, remove `command`, set `"mouseinputenabled" "0"`, and put a Click button over the row with `"command" "engine toggle r_drawviewmodel"`.

### A styled cvar toggle (always shows the real state)

A logged toggle can drift from its cvar (the console, a config, a server resetting cheat cvars). A `CvarToggleCheckButton` can't: it reads the cvar every frame. So stack several with `"mouseinputenabled" "0"` as display layers and put one click button on top.

`CheckButton` never paints a background or border, so **every layer is text**, colored with `defaultFgColor_override` (off) and `selectedFgColor_override` (on):

- **Fill:** Marlett `g` is a filled square, 0.75 em wide (at size 44 it covers a 30-unit tile). Scheme font: `"name" "Marlett"`, `"symbol" "1"`, `"range" "0x0000 0x007F"`.
- **Edges:** more squares shifted so only a strip shows, under the body for a top edge, or pushed down for a bottom edge or lamp.
- **Shadow:** the same square in a font with `"blur"` (12 at size 56), raised so only its soft bottom edge falls in the tile.
- **Icon:** the icon glyph, dim off and colored on.

```
"Tile"   // clips its children, which hides each checkbox's box
{
    "ControlName" "EditablePanel"  "wide" "30" "tall" "30"
    "Fill"  { "ControlName" "CvarToggleCheckButton" "cvar_name" "cl_hud_minmode" "mouseinputenabled" "0" "zpos" "1"
              "xpos" "-36" "ypos" "0" "wide" "66" "tall" "30"           // the text starts 29 right, so the square starts near -7
              "font" "mh_Fill" "labelText" "g"
              "fgcolor" "65 66 55 255" "defaultFgColor_override" "65 66 55 255" "selectedFgColor_override" "28 29 24 255" }
    "Click" { ...Click template, "zpos" "10", "command" "engine toggle cl_hud_minmode",
              "font" "<the icon's font>" "labelText" "<the icon>" "textAlignment" "center",
              "defaultFgColor_override" "0 0 0 0" "armedFgColor_override" "White"   // invisible until hovered
              "paintborder" "1" "border_default" "NoBorder" "border_armed" "mh_HoverBorder" "border_selected" "mh_PressBorder" }
}
```

- **Hiding the box:** checkboxes force west alignment and draw their box first, so shift each left by where its text starts (29 units at 1440p with `Marlett` at tall 20) and let the tile clip the box. Part of that gap is an unscaled 6 px, so it can be a unit or two off at other resolutions. For the icon, use a clipping panel the icon's width, centred.
- **Hover and press come from the click button**, since the layers never get mouse input. Give it the same glyph, invisible until hovered, a hover border, and `border_selected` (shown while held).
- **Cvars that reload the HUD** (`cl_hud_minmode`) close the pause menu: `"engine gameui_preventescape; toggle cl_hud_minmode; wait 10; gameui_allowescape"`.
- `toggle <cvar> 0 2` keeps a non-1 value, and the checkbox still counts it as on.

### A logged checkbox (HUD options)

For a setting that isn't a cvar, draw the tick yourself and log it:

```
// panels: Row_Trails > Box (empty square), Tick (visible 1 by default), Label, Click
// default on: an empty mh_chk_trails.txt means "on"

alias mh_trails_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_trails.txt"
alias mh_trails_log   "con_logfile cfg/myhud/mh_trails.txt"
alias mh_chk_trails_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_chk_trails.txt"
alias mh_chk_trails_log   "con_logfile cfg/myhud/mh_chk_trails.txt"
alias mh_st_trails_clear  "sixense_clear_bindings; sixense_write_bindings myhud/mh_st_trails.txt"
alias mh_st_trails_log    "con_logfile cfg/myhud/mh_st_trails.txt"

alias mh_chk_trails_off "mh_chk_trails_clear; mh_chk_trails_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_Visuals; echo {; echo Row_Trails; echo {; echo Tick; echo {; echo visible; echo 0; echo }}}}}}; mh_unlog"   // hides the tick

// what the next click does; the state script stores one of these names
alias mh_trails_set_on  "alias mh_trails_toggle mh_trails_off"
alias mh_trails_set_off "alias mh_trails_toggle mh_trails_on"

alias mh_trails_on  "mh_trails_clear; mh_chk_trails_clear; mh_st_trails_clear; mh_st_trails_log; echo mh_trails_set_on; mh_unlog; mh_trails_set_on"
alias mh_trails_off "mh_trails_clear; mh_trails_log; echo #base; echo ../../custom/myhud/materials/effects/t/off.vmt; mh_unlog; mh_chk_trails_off; mh_st_trails_clear; mh_st_trails_log; echo mh_trails_set_off; mh_unlog; mh_trails_set_off"

mh_trails_set_on                                  // default state is on
exec myhud/mh_st_trails.txt                       // at startup: restores the saved direction
```

Click: `"command" "engine mh_trails_toggle; mh_reload_mats; hud_reloadscheme"`.

To skip the state script, use two click areas instead of a toggle: one shown while on (runs `mh_trails_off`), one while off (runs `mh_trails_on`), their `visible` logged with the tick's.

## Radio group

One file shows the selected marker, a second applies the value.

```
// panels: Row_Size > Opt_Small { Marker visible 0, Click }, Opt_Medium { Marker, Click }, Opt_Large { Marker, Click }
// defaults: Opt_Medium > Marker visible 1   (medium is the default, so the empty file means medium)
alias mh_size_small  "mh_size_clear; mh_size_log; echo #base; echo ../../custom/myhud/resource/ui/custom/size/small.res; mh_unlog; mh_rsize_small"
alias mh_rsize_small "mh_rsize_clear; mh_rsize_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_General; echo {; echo Row_Size; echo {; echo Opt_Medium; echo {; echo Marker; echo {; echo visible; echo 0; echo }}; echo Opt_Small; echo {; echo Marker; echo {; echo visible; echo 1; echo }}}}}}}; mh_unlog"
alias mh_size_medium "mh_size_clear; mh_rsize_clear"
```

Choosing a non-default option has to hide the default's marker as well as show its own.

## Stepped slider

A radio group styled as a range input. It can't be dragged: each step has an invisible button that moves the thumb. For a cvar, use `CCvarSlider`, which drags.

Steps 0 to 5, default 3, spacing 44:

```
"Row_Level"                            // on Page_General
{
    "ControlName" "EditablePanel"  "visible" "1"  "wide" "264" "tall" "46" ...
    // Track, Fill, Thumb: "ControlName" "Panel", "proportionaltoparent" "1", "paintbackground" "1", "mouseinputenabled" "0", own bgcolor_override
    "Track"   { ... "xpos" "22"  "ypos" "10" "zpos" "1" "wide" "220" "tall" "4" }      // 44 * 5 gaps
    "Fill"    { ... "xpos" "22"  "ypos" "10" "zpos" "2" "wide" "132" "tall" "4" }      // wide = 44 * step
    "Thumb"   { ... "xpos" "147" "ypos" "5"  "zpos" "3" "wide" "14"  "tall" "14" "PaintBackgroundType" "2" }   // xpos = 15 + 44 * step
    "Num_0"   { "ControlName" "CExLabel" "labelText" "0" "xpos" "0"  "ypos" "29" "zpos" "1" "wide" "44" "tall" "14" "textAlignment" "center" "mouseinputenabled" "0" ... }
    "Num_1"   { ... "labelText" "1" "xpos" "44" }                                      // up to Num_5
    "Click_0" { ...Click template, "xpos" "0",  "wide" "44", "border_armed" "NoBorder", "command" "engine mh_level_0; hud_reloadscheme" }
    "Click_1" { ...Click template, "xpos" "44", "wide" "44", "border_armed" "NoBorder", "command" "engine mh_level_1; hud_reloadscheme" }   // up to Click_5
}
```

```
// list mh_level.txt in mh_state.res
alias mh_level_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_level.txt"
alias mh_level_log   "con_logfile cfg/myhud/mh_level.txt"
alias mh_level_0 "mh_level_clear; mh_level_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_General; echo {; echo Row_Level; echo {; echo Fill; echo {; echo wide; echo 0; echo }; echo Thumb; echo {; echo xpos; echo 15; echo }}}}}}; mh_unlog"
alias mh_level_1 "mh_level_clear; mh_level_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_General; echo {; echo Row_Level; echo {; echo Fill; echo {; echo wide; echo 44; echo }; echo Thumb; echo {; echo xpos; echo 59; echo }}}}}}; mh_unlog"
alias mh_level_3 "mh_level_clear"      // the default
// mh_level_2, 4 and 5 follow the same pattern
```

- **Positions:** with spacing `S`, button `n` is at `S * n`, `S` wide, centred at `S / 2 + S * n`. The thumb's `xpos` is that centre minus half its width. The track starts at `S / 2` and is `S * (steps - 1)` wide. Change panels and aliases together.
- Put the buttons directly in the row (same `actionsignallevel`, `4` here), as wide as the spacing, with `zpos` above the thumb.
- Each alias sets the thumb's `xpos` and the fill's `wide`. There's no default marker to hide. `Fill` is optional.
- The thumb can be a pixel off-centre at some resolutions.
- These aliases only move the slider. Apply the setting in every alias too, the default included, as in the radio group.

## Dropdown

A radio group whose options sit in a popover.

```
"Dd_Font"
{
    "ControlName" "EditablePanel" ... "wide" "120" "tall" "20"
    "Cur_Default"  { "ControlName" "CExLabel" "labelText" "Default"  "visible" "1" ... "mouseinputenabled" "0" }
    "Cur_Mono"     { "ControlName" "CExLabel" "labelText" "Mono"     "visible" "0" ... }
    "Arrow"        { "ControlName" "CExLabel" "labelText" "v" ... }
    "Click"        { ...Click template, "command" "engine mh_open_dd_font; hud_reloadscheme" }
}
"Dd_Font_List"                         // a sibling with high zpos so it draws over later rows
{
    "ControlName" "EditablePanel" "visible" "0" "zpos" "50"
    "pin_to_sibling" "Dd_Font" "pin_corner_to_sibling" "PIN_TOPLEFT" "pin_to_sibling_corner" "PIN_BOTTOMLEFT"
    "Bg"        { "ControlName" "Panel" "wide" "f0" "tall" "f0" "paintbackground" "1" "bgcolor_override" "mh_Black" }
    "Opt_Default" { "ControlName" "CExLabel" "labelText" "Default" "ypos" "0"  "tall" "20" "mouseinputenabled" "0" ... }
    "Opt_Default_Click" { ...Click template, "ypos" "0", "tall" "20", "command" "engine mh_font_default; mh_popup_clear; hud_reloadscheme" }
    "Opt_Mono"    { ... "ypos" "20" }
    "Opt_Mono_Click" { ... "ypos" "20", "command" "engine mh_font_mono; mh_popup_clear; hud_reloadscheme" }
}
```

```
alias mh_open_dd_font "mh_popup_clear; mh_popup_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_Fonts; echo {; echo Dd_Font_List; echo {; echo visible; echo 1; echo }}}}}; mh_unlog"
alias mh_font_mono    "mh_fontsel_clear; mh_fontsel_log; echo X; echo {; echo MainMenuOverride; echo {; echo MH_Menu; echo {; echo Page_Fonts; echo {; echo Dd_Font; echo {; echo Cur_Default; echo {; echo visible; echo 0; echo }; echo Cur_Mono; echo {; echo visible; echo 1; echo }}}}}}; mh_unlog; ...apply the font..."
```

- The open list uses the popup file, so another popover or a restart closes it.
- A full-page Catch button behind the list (`zpos` below the list, above the page) closes it on an outside click.
- The selected option can be its own button above the list that only closes it, so clicking it doesn't re-run the setting.
- Chain options with `pin_to_sibling` (`PIN_TOPLEFT` → `PIN_BOTTOMLEFT`) so adding one doesn't mean renumbering every `ypos`.

## A scrolling list

`CExScrollingEditablePanel` scrolls its children. The range is the lowest child's bottom (hidden children count), measured at layout. Put **every row in one child box with no `ypos`**:

```
"List"
{
    "ControlName" "CExScrollingEditablePanel" "xpos" "0" "ypos" "36" "wide" "304" "tall" "396" "restrict_width" "0"
    "ScrollBar" { "xpos" "rs1" "ypos" "0" "wide" "4" "tall" "f0" "zpos" "1000" "proportionaltoparent" "1" "nobuttons" "1"
                  "Slider" { "PaintBackgroundType" "0" "fgcolor_override" "mh_Line" } }   // no ControlName: the panel makes its own
    "Content"                                   // no ypos, on purpose
    {
        "ControlName" "EditablePanel" "xpos" "0" "wide" "304" "tall" "620"
        "Row_1" { ... }
        "Pop_Font" { ... }                      // popovers in here scroll with their row
    }
}
```

- **No `ypos`:** each reload puts children back at their `.res` position while the bar keeps its value, so the content jumps to the top and scrolling breaks. A block without `ypos` keeps its panel where it is.
- `restrict_width 0`, or every child is narrowed by the bar's width, even when it's hidden.
- **Keep `Content`'s height fixed** (logging a different height leaves a stale scroll range), at least the list's height so popovers have room below the last row. Open popovers upwards near the end.
- Content that changes with a logged file (accordion sections) works best as one scroll panel per state, each with fixed content, shown by the view file. There's no key to set a scroll position.
- Nothing can scroll a list from a command, so popovers must be inside the list to follow their row.

## Sliders and text

- `CCvarSlider` (`cvar_name`, `minvalue`, `maxvalue`) sets a cvar when released. Captions come from the range. For other settings, use a stepped slider.
- Text input can't feed `#base` log. Offer fixed choices.

## Saved state at startup

The startup script (`animations-and-scripts.md`) should:

1. Create `tf/cfg/<hud>/` if missing (`base-log.md`).
2. Define every alias.
3. `exec` each saved state script (`exec myhud/mh_st_trails.txt`).
4. Clear transient files (popovers, open dropdowns).
5. Run `hud_reloadscheme`.

Logged `#base` files need nothing: they're read when the HUD loads.

## First run

Run something once, ever, by checking whether a file exists:

```
alias mh_firstrun "exec mh_first_run"                        // default: run the first-run script
alias mh_skip_firstrun "alias mh_firstrun mh_popup_clear"    // point it at a harmless command
exec myhud/mh_firstrun_done.txt                              // if it exists, it holds "mh_skip_firstrun"
mh_firstrun
```

At the end of `mh_first_run.cfg`: `sixense_clear_bindings; sixense_write_bindings myhud/mh_firstrun_done.txt; con_logfile cfg/myhud/mh_firstrun_done.txt; echo mh_skip_firstrun; mh_unlog`.

- **Log only that one word.** `echo alias; echo mh_firstrun` makes `exec` _run_ `mh_firstrun`, so it runs every launch and appends another copy each time. If a HUD shipped with that bug, use a new file name.
- To show something again after an update, version the file name (`mh_welcome_270_done.txt`).

## Folder-name warning

Logged pointers to `../../custom/myhud/...` only resolve if the HUD folder has exactly that name. Warn when it doesn't:

```
// resource/ui/mainmenuoverride.res
"#base" "../../../../custom/myhud/resource/ui/mh_folder_ok.res"    // found only if the folder name is right
"#base" "mh_folder_warning.res"                                     // shows a full-screen warning panel
```

`mh_folder_ok.res` sets the warning panel's `visible`, `wide` and `tall` to `0`. It's listed first, so it wins when found.
