# Animations, binds, startup scripts, shaders

## hudanimations

`scripts/hudanimations_manifest.txt` lists the animation files:

```
"hudanimations_manifest"
{
    "file" "scripts/hudanimations.txt"
    "file" "../../cfg/myhud/mh_anim_hitmarker.txt"     // a logged file: animations can be options too
    "file" "scripts/hudanimations_tf.txt"
}
```

**The first definition of an event wins.** Put overrides and logged files _before_ the stock `hudanimations_tf.txt`. An empty logged file falls through to the next file's version.

```
event HudHealthBonusPulse
{
    Animate  PlayerStatusHealthBonusImage  Alpha  "255"  Linear  0.0  0.2
    Animate  PlayerStatusHealthValue  FgColor  "mh_Buff"  Linear  0.0  0.0
    RunEvent  HudHealthBonusPulseLoop  0.4
}
```

| Command | Arguments |
| --- | --- |
| `Animate` | panel, variable, value, interpolator, start delay, duration |
| `RunEvent` / `StopEvent` | event, delay |
| `RunEventChild` | panel, event, delay (the event scoped to that child) |
| `SetVisible`, `SetInputEnabled` | panel, 0/1, delay |
| `StopAnimation` | panel, variable, delay |
| `StopPanelAnimations` | panel, delay |
| `SetFont`, `SetTexture`, `SetString` | panel, variable, value, delay |
| `PlaySound` | delay, sound |
| `FireCommand` | delay, command: sent to the panel's `OnCommand`, not the console |

- Interpolators: `Linear`, `Accel`, `Deaccel`, `Spline`, `Pulse <frequency>`, `Flicker <randomness>`, `Gain <bias>`, `Bias <bias>`, `Bounce`.
- Variables: `xpos`, `ypos`, `wide`, `tall`, `Position "x y"`, `Size "w h"`, `FgColor`, `BgColor`, `Alpha`, plus any `CPanelAnimationVar` the panel's class declares.
- Colors are scheme names or `"R G B A"`. Positions are in units.
- Find the events the game fires in the stock `hudanimations_tf.txt` and in the SDK (`StartAnimationSequence`).
- `testhudanim <event>` runs an event from the console or an alias, **but only with `sv_cheats 1`**. On the main menu a button can set `sv_cheats 1` first; in-game it only works on servers with cheats on.

## Input display and other key-driven HUD

**These need `sv_cheats 1`** (they use `testhudanim`): they work on cheat-enabled servers (jump servers usually) and local games, not normal servers. Say so in the feature's description.

Wrap the game's commands in HUD aliases that also fire animations:

```
alias +mh_jump "+jump; testhudanim MH_KeyPress_Jump"
alias -mh_jump "-jump; testhudanim MH_KeyRelease_Jump"
```

```
event MH_KeyPress_Jump   { Animate KeyJump BgColor "mh_KeyDown" Linear 0 0 }
event MH_KeyRelease_Jump { Animate KeyJump BgColor "mh_KeyUp"   Linear 0 0 }
```

Users must bind keys to `+mh_jump` instead of `+jump`: list the aliases in `kb_act.lst` and say so in the install notes. For features that change what a key does (a mirrored mode), add a middle alias layer (`+mh_moveleft` → `+mh_l_moveleft`) and redefine it when the mode changes.

## kb_act.lst

`scripts/kb_act.lst` fills Options > Keyboard with `"command" "label"` pairs:

```
"blank"      "=========================="
"blank"      "MYHUD BINDS"
"blank"      "=========================="
"+mh_jump"   "#Valve_Jump"
"mh_toggle_tp" "Thirdperson (toggle)"
```

`"blank"` lines are headers. Labels can be tokens or plain text. Copy the stock file and add to it: a missing stock line disappears from the menu.

## Startup scripts

- `cfg/valve.rc` runs at launch. The HUD's copy replaces the stock one, so keep its lines (`exec joystick.cfg`, `exec autoexec.cfg`, `stuffcmds`, `startupmenu`) and add `exec mh_setup.cfg`. Another mod's `valve.rc` can win instead: tell users to add `exec mh_setup` to their `autoexec.cfg` if options stop working.
- `mh_setup.cfg` order: `con_timestamp 0` → aliases → each option's cfg → first-run check → `exec` saved state scripts → clear transient logged files → `hud_reloadscheme` (`custom-controls.md`, "Saved state at startup").
- Define aliases a menu calls in files exec'd at startup, never only inside a button's command.
- Config files the user is expected to edit can be named `#mh_*.cfg` so they sort first.
- `host_writeconfig <file> full` saves every cvar. Pair it with `exec` to protect user settings around commands that change cvars.

## Screenspace shaders

A HUD can post-process the whole screen with a custom pixel shader (reference: cueki's hud-screenspace-shaders):

1. Put compiled shaders in `shaders/fxc/<name>_ps20b.vcs`.
2. Add a material:

```
// materials/vgui/replay/thumbnails/sh/night.vmt
screenspace_general
{
    $pixshader "night_ps20b"
    $basetexture "_rt_FullFrameFB1"
    $x360appchooser 1
    $copyalpha 1
    $ignorez 1
}
```

3. Draw it full screen with an `ImagePanel` (`"image" "replay/thumbnails/sh/night"`, `scaleimage 1`, `wide f0`, `tall 480`, very low `zpos`, `mouseinputenabled 0`): a HUD element in hudlayout for gameplay, a panel in `MainMenuOverride` for menus.
4. Set `mat_viewportscale 0.9999999` and `mat_viewportupscale 1` while the shader is on (the full-frame texture needs them), and `mat_viewportscale 1` when it's off.
5. Make it an option with a logged file `#base`d into the panel's file: a pointer to a variant with another `image`, or inline `visible 0`.

## Mirror world (combining mechanisms)

- **Picture:** a `flipy` screenspace shader on a full-screen panel, plus a copy in `MainMenuOverride` (enabled by a logged inline `visible 1`) so menus flip too.
- **Mouse:** `m_yaw -0.022`. Restore `m_yaw 0.022` in the setup script in case the game closed while mirrored.
- **Keys:** swap the middle alias layer (`+mh_moveleft` → `+mh_l_moveright`).
- **State:** a logged file holding the name of an alias that re-enters the mode, `exec`d at startup.
- Audio and damage numbers aren't mirrored.
