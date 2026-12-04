# Pure-Rust SVG Path Rasterizer & Canvas Glyphs Reference

## 1. DPI-Aware Texture Caching (`icons.rs`)

```rust
use egui::{pos2, Color32, ColorImage, Id, Painter, Pos2, Rect, TextureHandle, TextureOptions, Vec2};

pub fn paint_lucide(
    ctx: &egui::Context,
    painter: &Painter,
    d: &'static str,
    center: Pos2,
    size: f32,
    color: Color32,
) {
    let ppp = ctx.pixels_per_point();
    let px = (((size * ppp) as usize + 1) & !1).clamp(12, 160);
    let key = Id::new(("lucide_icon", d.as_ptr() as usize, px));
    let tex = ctx
        .data(|data| data.get_temp::<TextureHandle>(key))
        .unwrap_or_else(|| {
            let img = rasterize_lucide(d, px, 1.9);
            let t = ctx.load_texture(format!("lucide-{px}"), img, TextureOptions::LINEAR);
            ctx.data_mut(|data| data.insert_temp(key, t.clone()));
            record_icon_key(ctx, key);
            t
        });
    let min = ((center.to_vec2() * ppp - Vec2::splat(px as f32 / 2.0)).round() / ppp).to_pos2();
    let rect = Rect::from_min_size(min, Vec2::splat(px as f32 / ppp));
    painter.image(
        tex.id(),
        rect,
        Rect::from_min_max(pos2(0.0, 0.0), pos2(1.0, 1.0)),
        color,
    );
}
```

## 2. 4× Supersampled Scanline Coverage Pipeline

1. **Tokenize & Flatten (`flatten_paths`)**: Parse `M/m`, `L/l`, `H/h`, `V/v`, `C/c`, `S/s`, `A/a`, `Z/z` from `24×24` SVG `d` strings; subdivide cubic Beziers (12 steps) and elliptical arcs (`flatten_arc`, 4–36 steps).
2. **Scale & Stroke (`stroke_outline`)**: Scale points by `px as f32 / 24.0`, then expand each segment into a quad + 12-gon round joint/cap circles of radius `stroke_units * scale / 2.0`.
3. **4× Coverage (`coverage`)**: Sample `LINES = 4` sub-scanlines per pixel row using even-odd/non-zero winding rule, accumulating horizontal pixel coverage into `[0.0, 1.0]`, and emit `Color32::from_white_alpha((c * 255.0) as u8)` so `painter.image(..., tint_color)` tints cleanly in a single draw call.

## 3. Canvas Micro-Widgets (`widgets.rs`)

```rust
use egui::{pos2, CornerRadius, FontId, Painter, Pos2, Rect, Shape, Stroke, Ui};

pub fn paint_equalizer_bars(painter: &Painter, rect: Rect, time: f64, color: Color32) {
    let bar_w = (rect.width() * 0.22).max(2.4);
    let gap = (rect.width() - bar_w * 3.0) / 2.0;
    let freqs = [5.2f64, 7.1, 6.0];
    let phases = [0.0f64, 2.1, 4.3];
    let cr = CornerRadius::same(2);
    for i in 0..3 {
        let wave = ((time * freqs[i] + phases[i]).sin() * 0.5 + 0.5) as f32;
        let h = rect.height() * (0.28 + 0.70 * wave);
        let x = rect.left() + i as f32 * (bar_w + gap);
        let bar = Rect::from_min_max(pos2(x, rect.bottom() - h), pos2(x + bar_w, rect.bottom()));
        painter.rect_filled(bar, cr, color);
    }
}

pub fn text_elided(
    ui: &Ui,
    pos: Pos2,
    text: &str,
    font: FontId,
    color: Color32,
    max_width: f32,
) -> Rect {
    let mut job = egui::text::LayoutJob::single_section(
        text.to_string(),
        egui::text::TextFormat::simple(font, color),
    );
    job.wrap = egui::text::TextWrapping::truncate_at_width(max_width.max(12.0));
    let galley = ui.fonts_mut(|f| f.layout_job(job));
    let rect = Rect::from_min_size(pos, galley.size());
    ui.painter().galley(pos, galley, color);
    rect
}
```
