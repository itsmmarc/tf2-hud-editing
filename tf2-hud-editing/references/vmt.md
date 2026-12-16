# VMTs: #base log, texture swaps and proxy maths

A `.vmt` is KeyValues, so `#base` works as in `.res` files: own keys win, then bases top to bottom (`base-log.md`). A HUD overrides a game material by placing a VMT at the same path under `materials/`, and makes it configurable by `#base`ing a logged file.

## The configurable-material pattern

```
// materials/effects/stickytrail_red.vmt (overrides the game's material)
// Fallback: uncomment one line if the menu option doesn't work for you
// #base t/red.vmt
#base ../../../../cfg/myhud/mh_trail.txt   // logged pointer: empty = default
#base stickytrail_red_def.vmt              // the full default material (a copy of the original)

"UnlitGeneric"
{}
```

- The overriding file holds only `#base` lines and an empty shader block. That block's shader name is used; the bases' root names are ignored.
- `_def.vmt` holds every key the material needs. Variants hold only what changes:

```
// materials/effects/t/red.vmt
"UnlitGeneric" { "$color" "{ 255 0 0 }" }
```

```
alias mh_trail_clear "sixense_clear_bindings; sixense_write_bindings myhud/mh_trail.txt"
alias mh_trail_log   "con_logfile cfg/myhud/mh_trail.txt"
alias mh_trail_red   "mh_trail_clear; mh_trail_log; echo #base; echo ../../custom/myhud/materials/effects/t/red.vmt; mh_unlog"
alias mh_trail_default "mh_trail_clear"
```

- **Texture:** the variant sets `$basetexture`.
- **Scalar variable:** inline, no variant file: `echo x; echo {; echo $enableRainbow; echo 1; echo }`.
- **Vector variable** (`"[1 0 0]"`, `"{255 0 0}"`): a variant file and a pointer, since logged values can't contain spaces.

### Path depth in VMTs

VMTs count like `.res` files: from the folder of the file with the `#base` line, climb out of the HUD folder to `tf/`. That's `../` × (folders between `materials/` and the file + 3):

| VMT | To reach `tf/cfg/myhud/x.txt` |
| --- | --- |
| `materials/effects/x.vmt` | `../../../../cfg/myhud/x.txt` |
| `materials/speedo/colors/x.vmt` | `../../../../../cfg/myhud/x.txt` |
| `materials/models/weapons/w_stickybomb/x.vmt` | `../../../../../../cfg/myhud/x.txt` |

- **One fewer `../` (+2) fails on Linux.** Linux resolves each `..` against real folders, so from the HUD folder it lands in `tf/custom/` (checked with `strace`). It works on Windows, probably because Windows simplifies the path as text and the `tf/download/` search path then lands on `tf/cfg/` (_untested_).
- **A VMT `#base`d by another VMT counts from its own folder**, not the first one's: `x/../y/` resolves to `y/`, so the count doesn't depend on the chain. A shared base reached from several folders needs no extra `../`.
- Paths grow with nesting as in `.res` chains, so keep proxy logic in a shallow folder (`materials/speedo/`).

### Applying material changes

- **`hud_reloadscheme` and `toggle mat_aaquality` never reread a VMT**, whether the change is in a logged file, a base or the VMT itself. Use `mat_reloadmaterial <path under materials/, no .vmt>` or `mat_reloadallmaterials`, a map change, or a restart. A material that hadn't been drawn yet can look as if a reload applied it.
- **Both reload commands need `sv_cheats 1`.**
  - On the main menu there's no server, so a button can turn cheats on first: `"command" "engine sv_cheats 1; exec mh_reloadmats"`.
  - In-game they only work on servers with cheats on (jump servers usually). Elsewhere the option applies at the next launch: say so in the option.
  - Keep a script listing every configurable material (`cfg/mh_reloadmats.cfg`, one `mat_reloadmaterial` per line) and run it after any material option.
- World and model materials:
  - A map that packs its own copy of a texture overrides the HUD's (check with `mat_texture_list 1`), and the HUD's may need reloading after it.
  - Overriding tool textures (`tools/toolstrigger`, `toolsblack`) can break the user's map compiles in Hammer. Document it.
  - An option that works on Windows but not on Linux usually has one `../` too few (see "Path depth in VMTs").

## Material proxies

Proxies run each frame the material draws and write results into material variables, so a HUD can do arithmetic on player data and drive textures with it.

```
"UnlitGeneric"
{
    "$basetexture" "vgui/replay/thumbnails/mh/digits"
    "$translucent" "1"
    "$v"     "0"          // declare every variable you use
    "$10"    "10"         // srcVar* can't take literals, so constants are variables
    "$translate" "[0 0]"
    "Proxies"
    {
        "PlayerSpeed" { "scale" "1"  "resultVar" "$v" }
        "Divide"      { "srcVar1" "$v" "srcVar2" "$10" "resultVar" "$tmp" }
        "TextureTransform" { "translateVar" "$translate" "resultVar" "$basetexturetransform" }
    }
}
```

- Proxies run top to bottom every rendered frame. Variables keep their values between frames, so you can store previous values and timers.
- **Literals only work in some keys:**
  - `srcVar1`, `srcVar2`, `resultVar`, `lessEqualVar`, `greaterVar` and the `*Var` keys of `TextureTransform`/`MatrixRotate` are always variable names. A literal (`"srcVar2" "10"`) looks for a variable named `10`, and **the whole proxy is silently skipped**. Declare constants (`"$0" "0"`, `"$1" "1"`, `"$10" "10"`) in a shared constants file and `#base` it.
  - These take a number or a variable: `Clamp` `min`/`max`; `WrapMinMax`/`UniformNoise`/`Exponential` `minVal`/`maxVal`; `Exponential` `scale`/`offset`; `Sine` `sineMin`/`sineMax`/`sinePeriod`/`timeOffset`; `LinearRamp` `rate`/`initialValue`; `MatrixRotate` `angle`.
  - `scale` on `PlayerSpeed`/`PlayerPosition` is a plain number.
- Index vector components with `$pos[0]`.
- **Each loaded VMT runs its own copy of the proxies.** For variations of the same logic (each digit, left and right copies), give each a small VMT that sets a flag and `#base`s the shared logic, which reads the flag:

  ```
  // materials/speedo/h/d_l.vmt: the left digit
  "#base" "main.vmt"          // shared variables and proxies; declares "$isLeft" "0"
  "UnlitGeneric" { "$isLeft" "1" }
  ```

### Proxy reference

| Proxy | Keys | Result |
| --- | --- | --- |
| `Add`, `Subtract`, `Multiply`, `Divide` | `srcVar1`, `srcVar2`, `resultVar` | arithmetic |
| `Equals` | `srcVar1`, `resultVar` | copy |
| `Abs`, `Frac`, `Int` | `srcVar1`, `resultVar` | abs, fractional part, truncation |
| `Clamp` | `srcVar1`, `min`, `max`, `resultVar` | clamp |
| `LessOrEqual` | `srcVar1`, `srcVar2`, `lessEqualVar`, `greaterVar`, `resultVar` | src1 ≤ src2 ? lessEqualVar : greaterVar (the only branch) |
| `SelectFirstIfNonZero` | `srcVar1`, `srcVar2`, `resultVar` | src1 if non-zero, else src2 |
| `WrapMinMax` | `srcVar1`, `minVal`, `maxVal`, `resultVar` | wrap into a range (modulo) |
| `Exponential` | `srcVar1`, `minVal`, `maxVal`, `scale`, `offset`, `resultVar` | `scale * exp(src + offset)`, clamped |
| `Sine` | `sineMin`, `sineMax`, `sinePeriod`, `timeOffset`, `resultVar` | oscillation over time |
| `LinearRamp` | `rate`, `initialValue`, `resultVar` | grows with time |
| `UniformNoise` | `minVal`, `maxVal`, `resultVar` | random each frame |
| `GaussianNoise` | `mean`, `halfwidth`, `minVal`, `maxVal`, `resultVar` | random each frame |
| `CurrentTime` | `resultVar` | seconds since the map started |
| `PlayerSpeed` | `scale`, `resultVar` | local player's speed (u/s) |
| `PlayerPosition` | `scale`, `resultVar` | local player's position (vector) |
| `PlayerView`, `PlayerProximity`, `EntitySpeed`, `EntityRandom`, `PlayerTeamMatch` | `resultVar` (`scale` for the first two) | bound to the entity drawing the material: models only, not UI |
| `TextureTransform` | `centerVar`, `scaleVar`, `rotateVar`, `translateVar`, `resultVar` (usually `$basetexturetransform`) | moves the texture |
| `MatrixRotate` | `axisVar`, `angle`, `resultVar` | rotation matrix |
| `TextureScroll` | `textureScrollVar`, `textureScrollRate`, `textureScrollAngle` | scroll over time |
| `AnimatedTexture` | `animatedTextureVar`, `animatedTextureFrameNumVar`, `animatedTextureFrameRate` | play `.vtf` frames |
| `ToggleTexture` | `toggleTextureVar`, `toggleTextureFrameNumVar`, `toggleShouldWrap` | set the frame from a variable |

### Techniques

- **if/else:** compute a 0/1 flag with `LessOrEqual` (`lessEqualVar "$1"`, `greaterVar "$0"`), `Multiply` each value by the flag or its inverse, and `Add` them.
- **Throttle updates** (a value recomputed every frame flickers). Declare a fixed `$framerate` (e.g. `24`, in its own `#base`d file so a menu option can change it), then each frame:
  1. `Divide` `$1` by `$framerate` → `$interval`.
  2. `CurrentTime` → `$time`. `Subtract` `$oldtime` → `$elapsed`.
  3. `LessOrEqual` `$interval` vs `$elapsed` → `$update` (0/1).
  4. When `$update` is 1, copy the new value into the shown one and set `$oldtime` to `$time`.
  5. Reset `$oldtime` to 0 when it's above `$time` (a new map restarts `CurrentTime`).
- **Precision:** `CurrentTime` grows during a map and float precision drops, so proxy timers get noisier (flicker) on long-running maps.
- **Speedos:** `speedos.md`.

### Showing proxy materials

- Use an `ImagePanel` (`"image" "../speedo/h_sol/d_l"`) in a HUD element or in hudlayout. Proxies animate in the options window too; ones that read player data are _untested_ there.
- A proxy VMT can live anywhere under `materials/` and still work on `sv_pure` servers, if its texture is in an exempt folder and the VMT was loaded before joining (`hud-basics.md`, "sv_pure").
- Usual UI flags: `$ignorez 1`, `$translucent 1`, `$vertexcolor 1`, `$no_fullbright 1`.
