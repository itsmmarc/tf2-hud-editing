# Element types (`ControlName`)

`ControlName` picks the C++ class. Panels the code creates itself already exist, so their `ControlName` in the file does nothing. Panels the code doesn't know about are created from `ControlName`: that's how HUDs add their own labels, images and buttons.

In TF2 client files (HUD, main menu, TF2 dialogs), prefer the `CEx*` classes: they add `fgcolor`, `allcaps`, TF2 borders and localization. Engine dialogs (options, server browser, console) are created by `GameUI.dll`, which can only create plain `vgui_controls` classes, not `CEx*`, `CImageButton` or other `client.dll` controls.

**Before using a control not listed here, check that a file can create it in the live game:**

- **It needs a factory** (`DECLARE_BUILD_FACTORY` in the SDK). Use the registered name: the macro's first argument, or the second for `DECLARE_BUILD_FACTORY_CUSTOM_ALIAS`. (For `DECLARE_BUILD_FACTORY_DEFAULT_TEXT` the second argument is default text, so the name is `CBitmapImagePanel`.) Don't copy names from stock files: where code creates the panel, the file's `ControlName` can be wrong (`ImageButton`).
- **It must be in the DLL that creates the panel:** `tf/bin/x64/client.dll` for TF2 client files, `bin/x64/GameUI.dll` for the options window. Search the DLL for the name. Missing means it's not there; present doesn't prove a file can create it. Don't rely on a parent from another DLL.
- **It must be safe without code setup.** `MenuItem` assumes its parent is a `Menu` and can crash elsewhere.

For working examples, see `examples.md`.

## Containers

| ControlName | Use |
| --- | --- |
| `EditablePanel` | The general container: groups, pages, popovers. Can paint a background and border. |
| `Panel` | A bare rectangle for backgrounds and separators. Child blocks from a file don't draw. |
| `CExScrollingEditablePanel` | Scrolling container, mouse wheel works (`custom-controls.md`, "A scrolling list"). |
| `CScrollableList` | Like the above, but only code stacks its rows. Use `CExScrollingEditablePanel`. |
| `CMatchHistoryEntryPanel` | Animated accordion (a `CExpandablePanel` a file can create): `collapsed_height`, `expanded_height`, `resize_time`. A button directly inside it runs `toggle_collapse`. Set `ignorescheme 1` and hide its built-in `Container` and `BottomStats`. Starts closed each time it's created. |
| `Divider` | A line drawn with `ButtonDepressedBorder`, which is empty in TF2's `clientscheme.res`. On the main menu use a thin `Panel`; it does draw in the options window. |
| `ScrollableEditablePanel`, `PropertySheet`, `Frame`, `CExpandablePanel` | No factory: only code can create them. |

## Text

| ControlName | Use |
| --- | --- |
| `CExLabel` | Text in TF2 files: `labelText`, `font`, `fgcolor`, `textAlignment`, `allcaps`, `wrap`. |
| `Label` | Engine label, for engine dialogs. |
| `CExRichText`, `RichText` | Multi-line scrolling text, can load a `textfile`. On the main menu use `CExRichText`: `RichText` breaks after `toggle mat_aaquality`. |
| `CAutoFittingLabel` | Shrinks its font to fit. |
| `URLLabel` | Clickable link (`URLText`). |
| `TextEntry` | Can't feed logged state, and on the main menu it can't be typed in. |

## Buttons and inputs

| ControlName | Use |
| --- | --- |
| `CExButton` | TF2 button: `command`, borders and colors per state, sounds. The visible control or an invisible click area. |
| `CExImageButton` | `CExButton` with `image_default`, `image_armed`, `image_selected` and a `SubImage` block. |
| `Button` | Engine button. In engine dialogs, a transparent `Button` over an `ImagePanel` replaces an image button. |
| `CImageButton` | Old TF2 image button (stock files misname it `ImageButton`). Keep it where code expects it; **use `CExImageButton` for new buttons** (`inactiveimage` without `activeimage` can crash the game). |
| `CheckButton`, `CExCheckButton` | Checkbox. Not saved by itself; a file can set `selected`. Runs the same `command` checked or unchecked. `CExCheckButton` ignores `fgcolor` (use `defaultFgColor_override`) and adds nothing else. |
| `CvarToggleCheckButton` | Checkbox for a cvar (`cvar_name`). **Needs `"command" "ApplyChanges"`** to set the cvar on click. Can't run aliases. Only archived cvars survive restarts. Its text only changes color on hover while off. With mouse input off, it still follows the cvar every frame, so it can be a display under a click button (`custom-controls.md`). |
| `RadioButton` | **Never runs its `command`.** Use it as a display: log `selected` and put a `CExButton` over it. Grouped by parent and `SubTabPosition`. |
| `ToggleButton`, `ExpandButton` | Displays (a file can set `selected`) under a `CExButton`. `ExpandButton` is an arrow pointing right or down. |
| `CCvarSlider` | Sets a cvar when released (`cvar_name`, `minvalue`, `maxvalue`). Only code can read a plain `Slider`. For other settings, fake a stepped slider. |
| `ComboBox`, `MenuButton` | Their items come from code. Build dropdowns yourself (`custom-controls.md`). |

## Images and graphics

| ControlName | Use |
| --- | --- |
| `ImagePanel` | Draws a material (`image`, relative to `materials/vgui/`): `scaleImage`, `tileImage`, `drawcolor`, `fillcolor`. |
| `CTFImagePanel` | `ImagePanel` that swaps image by team (`teambg_1`, `teambg_2` red, `teambg_3` blue). |
| `ScalableImagePanel` | Nine-slice image (`src_corner_*`, `draw_corner_*`) for boxes at any size. |
| `CBitmapImagePanel` | `preserveAspectRatio` fits an image without stretching, plus `imageAlignment`. Otherwise use `ImagePanel` with `scaleImage 1`. |
| `CIconPanel` | An icon from `scripts/mod_textures.txt` (`icon`). |
| `CircularProgressBar` | A circular image filled to a fixed `progress`. |
| `RotatingProgressBar` | Turns from `start_degrees` towards `end_degrees` at `approach_speed` deg/s when its settings apply, even while hidden. Spinner: `progress 1` and a huge `end_degrees`. `rotating_*` values are real pixels. |
| `ContinuousProgressBar`, `ProgressBar` | Bars. A file can set a fixed `progress` (0 to 1). Moving one needs code (`progress` or the dialog variable named by `variable`). `AnalogBar` and `ContinuousAnalogBar` aren't in the live game. |
| `AnimatingImagePanel` | Only code starts it. Use an `ImagePanel` with an animated VMT. |
| `CTFParticlePanel` | Particle effects (`ParticleEffects` block). |
| `CModelPanel`, `CBaseModelPanel`, `CTFPlayerModelPanel` | 3D models (`model` block, `fov`, `angles_*`, `origin_*`). |
| `CItemModelPanel` | Item icon and name (`itemmodelpanel` block). |
| `CAvatarImagePanel` | Steam avatar; the player comes from code. |
| `CTFLogoPanel` | Animated TF2 logo. |
| `CExplanationPopup` | Tutorial callout (`explanation_title`, `explanation_body`, `next_explanation`). |

## HUD elements

HUD elements (`HudPlayerHealth`, `HudWeaponAmmo`, `CHudAccountPanel`, ...) are placed in `scripts/hudlayout.res`, and their contents come from their own `resource/ui/*.res`. Their labels can show `%variables%` (`%Health%`, `%Ammo%`), but only names that element's code sets: search the stock file or `src/game/client/tf/`.

The SDK has about 160 factory names (`DECLARE_BUILD_FACTORY` in `src/game/client/` and `src/vgui2/vgui_controls/`). For a `ControlName` not listed here, search the SDK for its class before assuming what it accepts.
