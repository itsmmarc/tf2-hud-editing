# Properties reference

Keys each control reads (Source SDK 2013 `ApplySettings`: `src/vgui2/vgui_controls/`, `src/game/client/econ/econ_controls.cpp`, `src/game/client/tf/vgui/`). Keys are case-insensitive. A class also reads every key of the classes it inherits from (in brackets). Search this file for a key or class.

`0/1` = boolean. _Color_ = a scheme color name or `"R G B A"`. _Border_, _Font_ = scheme names. _Image_ = path under `materials/vgui/` without extension.

## Panel (every control)

| Key | Value | Notes |
| --- | --- | --- |
| `ControlName` | class | `elements.md` |
| `fieldName` | name | Not read: blocks match panels by block name. Can be left out. |
| `xpos`, `ypos` | position | `r`, `c`, `s`, `p` prefixes and `+`/`-` (`hud-basics.md`). **Missing: the panel keeps its current position**, not 0. |
| `wide`, `tall` | size | `f`, `p`, `o`, `s` prefixes |
| `zpos` | int | draw order among siblings; missing keeps the current one |
| `visible` | 0/1 | default 1 |
| `enabled` | 0/1 | default 1; disabled buttons ignore clicks and use disabled colors |
| `proportionaltoparent` | 0/1 | prefixes measure the parent instead of the screen |
| `paintbackground`, `paintborder` | 0/1 | |
| `paintbackgroundtype` | 0/1/2 | rectangle, single texture, rounded corners |
| `RoundedCorners` | bitmask | with type 2: 1 TL, 2 TR, 4 BL, 8 BR, 15 all |
| `bgcolor_override`, `fgcolor_override` | _Color_ | |
| `border` | _Border_ | |
| `alpha` | 0–255 | whole panel, animatable |
| `mouseinputenabled` | 0/1 | default 1; 0 lets clicks through to panels below |
| `keyboardinputenabled` | 0/1 | |
| `actionsignallevel` | int | exact number of parents a click's command goes up; too high crashes the game |
| `pin_to_sibling` | sibling name | |
| `pin_corner_to_sibling`, `pin_to_sibling_corner` | `PIN_TOPLEFT` ... `PIN_CENTER_LEFT`, or 0–8 | `hud-basics.md` |
| `AutoResize` | 0–3 | none, right, down, both: grows with the parent (dialogs) |
| `PinCorner`, `UnpinnedCornerOffsetX/Y`, `PinnedCornerOffsetX/Y` | | with `AutoResize` |
| `tooltiptext` | string | |
| `tabPosition` | int | keyboard focus order |
| `IgnoreScheme` | 0/1 | skip scheme settings |
| `skip_autoresize` | 0/1 | EditablePanel |
| `usetitlesafe` | 0/1 | console title-safe area |
| `navUp`, `navDown`, `navLeft`, `navRight`, `navActivate`, `navBack`, `navToRelay` | panel name | controller navigation |
| `<key>_minmode` | | read instead of `<key>` with `cl_hud_minmode 1` |

## Label [Panel] / CExLabel [Label]

| Key | Value | Notes |
| --- | --- | --- |
| `labelText` | text or `#token` | `%name%` variables filled by code |
| `font` | _Font_ | |
| `textAlignment` | `north-west`, `north`, `north-east`, `west`, `center`, `east`, `south-west`, `south`, `south-east` | default `west` |
| `textinsetx`, `textinsety` | int | `textinsetx` only moves `west`/`east` text. `textinsety` applies to every alignment: a `center`ed label with 8 sits 8 below the middle. |
| `use_proportional_insets` | 0/1 | scale the insets |
| `wrap`, `centerwrap` | 0/1 | wrap lines; centre each wrapped line |
| `allcaps` | 0/1 | can truncate text (below) |
| `auto_wide_tocontents`, `auto_tall_tocontents` | 0/1 | size to the text |
| `associate` | panel name | focus that control on the label's hotkey |
| `brighttext`, `dulltext` | 0/1 | scheme bright/dull text color |
| `fgcolor` | _Color_ | CExLabel text color (also `fgcolor_override`) |

- **`allcaps 1` can cut text off with an ellipsis** even when it fits (`example_string` draws `EXAMP...`): the space is measured from the lowercase text. Write the text in upper case (the string or its token) and leave `allcaps` at 0. Use `allcaps 1` only when the string can't be changed (`%variables%`).
- **Text with `&` is cut off with an ellipsis** however wide the label (`"Clip && Reserve"` draws `Clip & Res...`), because `&` isn't measured. Wrapped text is never cut, so add `"centerwrap" "1"` to a centred label or `"wrap" "1"` to a left-aligned one. A short line wraps to itself and keeps its alignment.

## Button [Label] / CExButton [Button]

| Key | Value | Notes |
| --- | --- | --- |
| `command` | string | `engine <console commands>` runs console commands; other strings go to the parent's `OnCommand` |
| `default` | 0/1 | Enter activates it |
| `selected` | 0/1 | starts selected |
| `button_activation_type` | 0/1/2 | press+release, on press, on release |
| `stay_armed_on_click`, `stayselectedonclick` | 0/1 | |
| `sound_armed`, `sound_depressed`, `sound_released` | sound path | `UI/buttonclick.wav` |
| `defaultFgColor_override`, `armedFgColor_override`, `depressedFgColor_override`, `selectedFgColor_override`, `disabledFgColor_override`, `disabledfgcolor2_override` | _Color_ | text per state (armed = hover) |
| `defaultBgColor_override`, `armedBgColor_override`, `depressedBgColor_override`, `selectedBgColor_override`, `disabledBgColor_override` | _Color_ | background per state |
| `keyboardFocusColor_override`, `blinkFgColor_override` | _Color_ | |
| `border_default`, `border_armed`, `border_selected`, `border_disabled` | _Border_ | CExButton. Order: disabled → selected → armed → default → engine `ButtonBorder`/`ButtonDepressedBorder`. Pressing selects, so `border_selected` shows while held. |
| `fgcolor` | _Color_ | CExButton text color. Match `defaultFgColor_override`: a reload sets the text to `fgcolor` until the button next lays out (hover). |

## CExImageButton [CExButton]

| Key | Value |
| --- | --- |
| `image_default`, `image_armed`, `image_selected` | _Image_ |
| `image_drawcolor`, `image_armedcolor`, `image_depressedcolor`, `image_selectedcolor`, `image_disabledcolor` | `"R G B A"` only; scheme color names are ignored |
| `SubImage` | Block that sizes the button's own `ImagePanel` (`wide`/`tall` `f0`, `scaleImage` 1, `zpos` -1). **The image draws over the button's text**, so a button with text can only use see-through images; paint a flat face with `armedBgColor_override`. |

## CheckButton [ToggleButton → Button] / CvarToggleCheckButton

| Key | Value | Notes |
| --- | --- | --- |
| `cvar_name` | cvar | CvarToggleCheckButton |
| `cvar_value` | 0/1 | Only a starting state, replaced by the cvar's value. Doesn't choose which value counts as checked. |
| `smallcheckimage` | 0/1 | Draws with `MarlettSmall`, which stock `SourceScheme` lacks: on an options page, box and tick vanish. Leave it out of engine dialogs. |
| color overrides | `defaultFgColor_override`, `selectedFgColor_override`, ... | Work per checkbox. A cvar sets `selected`, so "on" uses the selected colors. |
| scheme | `CheckButton.TextColor`, `.BgColor`, `.Border1`, `.Border2`, `.Check`, `.SelectedTextColor`, `.DisabledFgColor`, `.DisabledBgColor`, `.ArmedBgColor` | |

A `CheckButton` never paints a background or border, so those keys do nothing. It forces west alignment and draws its box plus an unscaled 6 px gap before the text (text starts 29 units in at 1440p with `Marlett` at tall 20). See `custom-controls.md`, "A styled cvar toggle".

## Other controls

| Class | Keys |
| --- | --- |
| `RadioButton` [ToggleButton] | `SubTabPosition` (group id among siblings), `TabPosition` |
| `Slider` | `leftText`, `rightText`, `numTicks` (gaps), `rangeMin`, `rangeMax`, `thumbwidth` |
| `CCvarSlider` | `cvar_name`, `minvalue`, `maxvalue` (captions show the range) |
| `TextEntry` | `font`, `editable`, `maxchars`, `NumericInputOnly`, `textHidden`, `unicode`, `selectallonfirstfocus`, `selectionColor_override`, `selectionTextColor_override`, `defaultSelectionBG2Color_override` |
| `ComboBox` [TextEntry] | `border_override`, `Button` (arrow sub-block); items come from code |
| `RichText` | `text`, `textfile`, `maxchars`, `scrollbar` |
| `CExRichText` [RichText] | `font`, `fgcolor`, `image_up_arrow`, `image_down_arrow`, `image_up_arrow_mouseover`, `image_down_arrow_mouseover`, `image_line`, `image_box` |

## ImagePanel [Panel]

| Key | Value | Notes |
| --- | --- | --- |
| `image` | _Image_ | |
| `scaleImage` | 0/1 | stretch to the panel |
| `scaleAmount` | float | scale when not stretching |
| `scaleProportional` | 0/1 | |
| `tileImage`, `tileHorizontally`, `tileVertically` | 0/1 | |
| `positionImage` | 0/1 | default 1 |
| `drawcolor` / `drawcolor_override` | _Color_ | tint |
| `fillcolor` / `fillcolor_override` | _Color_ | background fill |
| `rotation` | 0–3 | 90° turns (`ROTATED_*`) |
| `border` | _Border_ | |

## Other image and graphics panels

| Class | Keys |
| --- | --- |
| `CTFImagePanel` [ImagePanel] | `teambg_1`, `teambg_2`, `teambg_3` (spectator/red/blue) |
| `ScalableImagePanel` | `image`, `src_corner_width`, `src_corner_height` (texture pixels), `draw_corner_width`, `draw_corner_height` (units), `drawcolor` |
| `CBitmapImagePanel` | `image`, `imagecolor`, `imageAlignment`, `preserveAspectRatio`, `filtered` |
| `AnimatingImagePanel` | `image` (base name), `frames`, `anim_framerate`, `scaleImage` |
| `CircularProgressBar` | `fg_image`, `bg_image` |
| `RotatingProgressBar` | `image`, `start_degrees`, `end_degrees`, `approach_speed`, `rot_origin_x_percent`, `rot_origin_y_percent`, `rotating_x`, `rotating_y`, `rotating_wide`, `rotating_tall` |
| `ProgressBar` | `progress`, `variable` (dialog variable name) |
| `CIconPanel` | `icon` (from `mod_textures.txt`), `scaleImage` |
| `CAvatarImagePanel` | `scaleImage` |
| `CTFParticlePanel` | `ParticleEffects` block of numbered entries: `particleName`, `particle_xpos`, `particle_ypos`, `particle_scale`, `angles`, `loop`, `start_activated` |
| `CBaseModelPanel` / `CTFPlayerModelPanel` | `fov`, `allow_rot`, `allow_pitch`, `allow_manip`, `render_texture`, `use_particle`, `force_pos`; `model` block: `modelname`, `skin`, `angles_x/y/z`, `origin_x/y/z`, `frame_origin_x/y/z`, `spotlight`, `animation` blocks |
| `CItemModelPanel` | `itemmodelpanel` block (`inventory_image_type`, `use_item_rendertarget`, `allow_rot`), plus nested label/image panels |
| `CExplanationPopup` | `explanation_title`, `explanation_body`, `next_explanation`, `callout_inparents_x/y`, `start_x/y/wide/tall`, `end_x/y/wide/tall` |

## Containers

| Class | Keys |
| --- | --- |
| `EditablePanel` | child blocks, `skip_autoresize` |
| `CExScrollingEditablePanel` | `allow_mouse_wheel_to_scroll`, `scroll_step`, `bottom_buffer`, `restrict_width` (default 1 narrows every child by the bar's width), `Scrollbar` block. See `custom-controls.md`, "A scrolling list". |
| `CExpandablePanel` | `expand_direction`, `collapsed_height`, `expanded_height`, `resize_time`, `invalidate_parent_on_resize` |
| `ScrollableEditablePanel` | `Scrollbar` block; one child is the content |
| `PropertySheet` | `tabskv`, `tabwidth`, `tabheight`, `tabheight_small`, `tabxfittotext`, `tabxindent`, `tabxdelta`, `yoffset`, `transition_time`, `activeborder_override`, `normalborder_override` |
| `Frame` | `title`, `title_font`, `settitlebarvisible`, `setclosebuttonvisible`, `clientinsetx_override`, `titletextinsetX`, `titletextinsetY`, `titlebarbgcolor_override`, `titlebarfgcolor_override`, `titlebardisabledbgcolor_override`, `titlebardisabledfgcolor_override`, `infocus_bgcolor_override`, `outoffocus_bgcolor_override` |
| `SectionedListPanel` | `linespacing`, `linegap`, `sectiongap` |
| `ListPanel` | `show_columns`, `autohide_buttons`, `autohide_scrollbar` |
| `MessageDialog` | `button_margin`, `button_separator`, `footer_tall`, `activity_indent`, `messagecolor`, `titlecolor`, `buttontextcolor` |

## Keys on scheme borders

- `backgroundtype` on a border is read by the panel using it.
- A line border's `inset "l t r b"` shrinks the area text paints in, not the background.
- `paintfirst 1` (paint under the background and text) only works on image borders (`scalable_image`, `image`). A line border always paints last, over text and children. To put a fill under a window title, use `FrameTitleBar.BgColor` and keep the line border's lines clear of the title.
