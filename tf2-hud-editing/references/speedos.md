# Speedos: speed, digits and colors

Speedos are proxy materials that compute a value and draw it as a number. The same digits work for other numbers, such as a height counter. Read `vmt.md` first for proxies, shared logic, throttling and display.

## Speed and colors

- **Speed from position:** differentiate `PlayerPosition` (`$pos[0]`, `$pos[1]`, `$pos[2]`) over the `CurrentTime` delta. Horizontal speed is `sqrt(dx² + dy²) / dt`. Approximate the square root iteratively or with `Exponential` and a log identity.
- **Colors by range:** compute a flag per range and blend `$color` from `$colorMain`/`$colorGood`/... variables. Ranges and colors can be separate `#base`d files, so the menu can log each one.

## Speedo digits

All three types use an _animated_ VTF and pick what to draw by writing `$frame`. **Use 0-99 by default:** the best balance of file size and proxy work.

| Type | Each frame holds | Frames | Materials per speedo | DXT5 size (frame size) | Reference |
| --- | --- | --- | --- | --- | --- |
| `0-9` | one digit | 11 | 10 centred, 4 right-aligned (up to 4 digits) | 45 KB (64 × 64), 180 KB (128 × 128 or 256 × 64) | Square: [older jumphud height counter](https://github.com/itsmmarc/jumphud/tree/dcdd00840db56894c6ad3490e59501d3d2335d21). Wide: [jumphud 2.5.2](https://github.com/itsmmarc/jumphud/tree/v2.5.2-Pre-Release) |
| `0-99` | two digits | 111 | 2 (up to 4 digits) | 1.8 MB (256 × 64) | [latest jumphud](https://github.com/itsmmarc/jumphud) |
| `0-3500` | the whole number | 3501 | 1 | 57 MB (256 × 64) | [jumphud 2.2.4](https://github.com/itsmmarc/jumphud/tree/e2a3fe7122d9067f32cedcb1f1d07c8221ce2072) |

Each material runs its own proxies, so fewer materials means less work.

For every type, **round or truncate to a whole number and clamp before choosing frames** (0–9999 for 0-9 and 0-99, 0–3500 for 0-3500). Otherwise `9.5` fails the 1-digit check (`<= 9`) but still draws as `9`. There's no minus sign: use `Abs` for signed values such as vertical speed.

### Positioning digits with wide frames (0-99 and wide 0-9)

Stack all of a speedo's digit panels at the **same position and size**, then shift each texture with `$basetexturetransform`:

`translate[0] = offset × $width / $totalWidth`

- `$width` is the digit spacing and `$totalWidth` the frame width, both in texture pixels. Update both if the frame resolution changes.
- `offset` is in digits. **Positive moves the image left.**
- A clamped VTF cuts off what moves past its edge; an unclamped one wraps it around. The generator's VTFs are clamped; jumphud 2.5.2's aren't.
- `$width` differs between fonts. When the user can switch fonts, log a width file with the texture pointer (or switch hardcoded translates too).

### 0-9: one digit per frame

- **Frames:** 0–9 draw `0`–`9`, centred. Frame 10 is blank.
- **Layouts:** wide frames positioned in the VMT (newer, jumphud 2.5.2, the generator's default), or square frames positioned in the `.res` (older; tick **Square** in the generator). Same frame order and logic.
- **Materials (centred):** one per digit place per number length, 1 + 2 + 3 + 4 = 10. jumphud names them `d<place>_<length>k`: `d2_3k` is the tens digit of a 3-digit number (the `k` doesn't mean thousands).
- **Logic:** each VMT sets `$digit` (1, 10, 100 or 1000) plus `$gt` and `$lt` for its length, and `#base`s the shared logic:
  1. Flag when `$gt < value <= $lt` (`LessOrEqual`). Pairs: `-1`/`9`, `9`/`99`, `99`/`999`, `999`/`9999` (`-1` lets 0 show).
  2. `q = Int(value / $digit)`, then `$frame = q - Int(q / 10) × 10`.
  3. If the flag is 0, `$frame = 10` (blank), so only the current length shows and there are no leading zeros.
- **Offsets** (centred, leftmost to rightmost, positive is left). Each material's offset is fixed, so hardcode it:

  | Length | Offsets |
  | --- | --- |
  | 1 | 0 |
  | 2 | 0.5, -0.5 |
  | 3 | 1, 0, -1 |
  | 4 | 1.5, 0.5, -0.5, -1.5 |

- **Square layout:** no `$basetexturetransform`. Put the digits in a container 4 × as wide as tall, each panel `"wide" "p0.25"`, `"tall" "f0"`, `"proportionaltoparent" "1"`, with `xpos` `cs` = `-(0.5 + offset × $width / $totalWidth)`. With spacing at half the frame width, a 4-digit number:

  ```
  "d4_4k" { "ControlName" "CTFImagePanel" "xpos" "cs-1.25" "wide" "p0.25" "tall" "f0" "proportionaltoparent" "1" "image" "../speedo/h_sol/d4_4k" }
  "d3_4k" { "ControlName" "CTFImagePanel" "xpos" "cs-0.75" "wide" "p0.25" "tall" "f0" "proportionaltoparent" "1" "image" "../speedo/h_sol/d3_4k" }
  "d2_4k" { "ControlName" "CTFImagePanel" "xpos" "cs-0.25" "wide" "p0.25" "tall" "f0" "proportionaltoparent" "1" "image" "../speedo/h_sol/d2_4k" }
  "d1_4k" { "ControlName" "CTFImagePanel" "xpos" "cs+0.25" "wide" "p0.25" "tall" "f0" "proportionaltoparent" "1" "image" "../speedo/h_sol/d1_4k" }
  ```

  - Panels overlap, which is fine: frames are transparent around the digit. Some fonts need small nudges.
  - Spacing lives in the `.res`, so another font's spacing needs other positions, not just another `$width`.
  - **Right-aligned numbers need only 4 materials**, one per place: skip `$gt`/`$lt` and blank a digit when `value < $digit`, except the ones digit.
  - Reference: [jumphud at `dcdd00840`](https://github.com/itsmmarc/jumphud/tree/dcdd00840db56894c6ad3490e59501d3d2335d21) (128 × 128 frames): `resource/ui/heighto_center.res` and `heighto_right.res`, materials in `materials/vgui/replay/thumbnails/heighto/`. Copy its layout but use the logic above (its `$gt` values are older).
- **Wide layout:** stack the panels and hardcode each material's translate. jumphud 2.5.2 has `thin` and `wide` translate sets for different fonts.
- **Match the texture to the layout.** Square frames can't use wide-frame translates: the larger shifts push glyphs past the frame edge.
- **Trade-off:** smallest texture, but a centred number runs the logic in 10 materials (4 right-aligned).

### 0-99: two digits per frame (recommended)

- **Frames:** 0–99 draw `0`–`99` without leading zeros, 100–109 draw `00`–`09`, 110 is blank. Each frame has a tens and a ones slot either side of centre, so frames 0–9 sit half a digit **right** of centre.
- **Materials:** left (`d_l`, `$isLeft 1`) for thousands and hundreds, right (`d_r`, `$isLeft 0`) for tens and ones, both `#base`ing the same logic.
- **Logic:** `high = Int(value / 100)`, `low = value - high × 100`.
  - Left: `$frame = high`, or 110 when `high` is 0.
  - Right: `$frame = low`, or `low + 100` when the value is over 99 and `low` under 10 (`105` draws `1` and `05`).
- **Offsets** (include the empty tens slot). They depend on the value, so compute them in the proxies, write `$translate[0]` and apply it with `TextureTransform`:

  | Length | Left | Right |
  | --- | --- | --- |
  | 1 | blank | 0.5 |
  | 2 | blank | 0 |
  | 3 | 1.5 | -0.5 |
  | 4 | 1 | -1 |

- **Trade-off:** bigger texture than 0-9 but only 2 materials, and still small enough to ship one per font.

### 0-3500: the whole number per frame

- **Frames:** frame N draws N, centred, no leading zeros, no blank frame.
- **Materials:** one. No digit splitting, `TextureTransform` or `$width`:

  ```
  "Clamp" { "srcVar1" "$value" "min" "0" "max" "3500" "resultVar" "$frame" }
  ```

- **Colors:** tint with `$color`, or bake colors into the frames (jumphud 2.2.4 does), which means regenerating the texture for any color or range change. jumphud 2.2.4's VTFs aren't in its repo: use it for the VMTs, panels and generator scripts.
- **Trade-off:** simplest logic, but a very large VTF, a full texture per font, and nothing above 3500.

### Making the texture

Use the **Speedo Digit Generator, https://magick.mmarc.net/**:

1. Upload a `.ttf` or `.otf`, then choose the type and resolution (the frame **height**; frames are 4 × as wide, so 64 gives 256 × 64). For 0-9 you can tick **Square**. 0-3500 is limited to height 256.
2. Set the font size after the resolution (changing resolution resets it). 0-99 and 0-3500 can add padding between digits, baked into the frames. Preview for clipped or overlapping glyphs.
3. Download `<font name>-speedo.zip`:
   - `<font name>-speedo.vtf`: white digits on transparent (DXT5, no mipmaps, clamped).
   - `max-char-width.txt`: the digit spacing in pixels, to use as `$width`. For 0-99 keep it (it matches the baked spacing). For 0-9 you can change it to adjust spacing. 0-3500 doesn't need it.
4. Put the VTF in the HUD's texture folder (under `vgui/replay/thumbnails/` or `vgui/logos/` for `sv_pure`) and point the digit material's `$basetexture` at it. Set `$width` and `$totalWidth` (0-99), or use them to work out each translate or `xpos` (0-9).
