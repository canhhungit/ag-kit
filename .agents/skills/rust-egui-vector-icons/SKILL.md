---
name: rust-egui-vector-icons
description: "Crisp 4x supersampled Lucide SVG path icons and custom animated canvas glyphs in pure Rust egui without resvg dependencies."
when_to_use: "When rendering sharp DPI-aware vector icons, spinners, equalizer bars, or elided text in Rust egui apps."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
version: 1.0.0
---

# Rust egui Pure-Rust Vector Icons & Canvas Glyphs

Rasterize standard `24×24` Lucide SVG path strings directly into `4×` supersampled anti-aliased `egui::TextureHandle`s cached per physical pixel size—zero `resvg`/`usvg` dependency bloat.

## When to Activate

- Adding sharp UI icons (Lucide SVG paths) in Rust `egui` that scale cleanly across DPI levels.
- Avoiding heavy external SVG parser crates while keeping binary size small.
- Building custom canvas indicators such as animated audio equalizer bars, arc spinners, or parametric heart buttons.

## Procedure

1. **Add the pure-Rust SVG path flattener & 4× coverage rasterizer (`icons.rs`)**:
   - Store icon geometry as standard `24×24` Lucide `d` path constants (`&'static str`).
   - Flatten `M`, `L`, `H`, `V`, `C`, `S`, `A`, `Z` commands into polylines, expand strokes with round caps/joins (`stroke_outline`), and compute `4×` vertical supersampled scanline winding coverage (`coverage`).
   - Cache the resulting `TextureHandle` in `ctx.data_mut` keyed by `(d.as_ptr() as usize, px)` where `px = (((size * pixels_per_point) as usize + 1) & !1).clamp(12, 160)`.
   - Snap the destination `Rect` to physical pixels (`((center * ppp - size/2).round() / ppp)`) before painting with tint `color`.
   - Maintain an icon key registry (`record_icon_key`) so `clear_icon_cache(ctx)` can release textures cleanly on hide-to-tray.
   - Reference implementation: [svg-rasterizer.md](./references/svg-rasterizer.md).

2. **Add animated canvas glyphs (`widgets.rs`)**:
   - `paint_equalizer_bars`: 3 vertical rounded bars driven by distinct sine frequencies (`5.2`, `7.1`, `6.0` rad/s) and phases (`0.0`, `2.1`, `4.3`).
   - `paint_spinner`: rotating `1.35 * PI` arc (`Shape::line`).
   - `text_elided`: `LayoutJob` with `TextWrapping::truncate_at_width(max_width)` for single-line ellipsis truncation without overflow.

## Verification

- Confirm icons render without blurry edges at both `1.0` and `2.0` `pixels_per_point` (HiDPI/Retina).
- Verify `clear_icon_cache(ctx)` drops cached `TextureHandle` entries without panicking on re-render.
