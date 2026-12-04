# Liquid Glass Theme & Widgets Reference (Rust `egui 0.33`)

## 1. Core Tokens, Anti-Stall Color Lerp & Spring Easing (`theme.rs`)

```rust
use std::sync::Arc;
use egui::{
    Color32, CornerRadius, CursorIcon, FontData, FontDefinitions, FontFamily, FontId, Stroke,
    Visuals,
};

const fn rgba(r: u8, g: u8, b: u8, a: u8) -> Color32 {
    Color32::from_rgba_premultiplied(
        ((r as u16 * a as u16 + 127) / 255) as u8,
        ((g as u16 * a as u16 + 127) / 255) as u8,
        ((b as u16 * a as u16 + 127) / 255) as u8,
        a,
    )
}

pub const BG_BASE: Color32 = Color32::from_rgb(8, 9, 13);
pub const GLASS_MODAL: Color32 = rgba(18, 19, 26, 238);
pub const GLASS_INPUT: Color32 = rgba(255, 255, 255, 16);
pub const ACCENT: Color32 = Color32::from_rgb(255, 85, 0);
pub const TEXT_PRIMARY: Color32 = rgba(247, 248, 252, 248);
pub const TEXT_SECONDARY: Color32 = rgba(210, 214, 226, 186);
pub const TEXT_MUTED: Color32 = rgba(184, 190, 208, 128);

pub const RADIUS_PANEL: CornerRadius = CornerRadius::same(20);
pub const RADIUS_CARD: CornerRadius = CornerRadius::same(14);
pub const RADIUS_ROW: CornerRadius = CornerRadius::same(11);

pub fn glass(alpha: f32) -> Color32 {
    Color32::from_white_alpha((alpha.clamp(0.0, 1.0) * 255.0).round() as u8)
}

pub fn shade(alpha: f32) -> Color32 {
    Color32::from_black_alpha((alpha.clamp(0.0, 1.0) * 255.0).round() as u8)
}

pub fn with_alpha(c: Color32, alpha: f32) -> Color32 {
    let a = (alpha.clamp(0.0, 1.0) * 255.0).round() as u8;
    Color32::from_rgba_unmultiplied(c.r(), c.g(), c.b(), a)
}

/// Guarantees exact u8 convergence (prevents fixed-point rounding stalls).
pub fn lerp_color(a: Color32, b: Color32, t: f32) -> Color32 {
    let t = t.clamp(0.0, 1.0);
    let step = |x: u8, y: u8| -> u8 {
        let diff = y as i16 - x as i16;
        if diff.abs() <= 1 {
            return y;
        }
        let next = (x as f32 + diff as f32 * t).round() as i16;
        if next == x as i16 {
            (x as i16 + diff.signum()).clamp(0, 255) as u8
        } else {
            next.clamp(0, 255) as u8
        }
    };
    Color32::from_rgba_unmultiplied(
        step(a.r(), b.r()),
        step(a.g(), b.g()),
        step(a.b(), b.b()),
        step(a.a(), b.a()),
    )
}

pub fn ease_out_cubic(t: f32) -> f32 {
    let inv = 1.0 - t.clamp(0.0, 1.0);
    1.0 - inv * inv * inv
}

pub fn anim_bool(ctx: &egui::Context, id: egui::Id, on: bool, secs: f32) -> f32 {
    ctx.animate_bool_with_time(id, on, secs)
}

pub fn spring_scale(ctx: &egui::Context, id: egui::Id, hovered: bool, pressed: bool) -> f32 {
    let h = ease_out_cubic(anim_bool(ctx, id.with("sp_h"), hovered, 0.14));
    let p = ease_out_cubic(anim_bool(ctx, id.with("sp_p"), pressed, 0.08));
    1.0 + 0.06 * h - 0.11 * p
}
```

## 2. System Font Loading (Low-RAM Optimization)

Drop unused built-in `egui` TTF buffers once system Regular/Semibold/Bold fonts are loaded (saves ~4–15 MB across `font_data` and glyph atlases). Remember to include macOS font paths (`/System/Library/Fonts/SFNS.ttf`, `/System/Library/Fonts/Helvetica.ttc`) alongside Windows & Linux paths when targeting macOS:

```rust
fn try_insert_font(defs: &mut FontDefinitions, key: &str, paths: &[&str]) -> bool {
    for path in paths {
        if let Ok(bytes) = std::fs::read(path) {
            defs.font_data
                .insert(key.to_string(), FontData::from_owned(bytes).into());
            return true;
        }
    }
    false
}
```

## 3. Liquid Glass Panel & Card Rendering (`widgets.rs`)

```rust
use egui::{pos2, Color32, CornerRadius, Mesh, Painter, Pos2, Rect, Shape, Stroke, StrokeKind};

pub fn soft_shadow(painter: &Painter, rect: Rect, radius: f32, blur: f32, alpha: f32) {
    if alpha <= 0.005 {
        return;
    }
    let shadow = egui::epaint::Shadow {
        offset: [0, (blur * 0.24).round() as i8],
        blur: blur.clamp(2.0, 64.0) as u8,
        spread: 0,
        color: shade(alpha),
    };
    painter.add(shadow.as_shape(rect, CornerRadius::same(radius.round() as u8)));
}

fn push_rounded_perimeter(rect: Rect, radius: f32, out: &mut Vec<Pos2>) {
    let r = radius.clamp(0.0, rect.width().min(rect.height()) * 0.5);
    const SEG: usize = 6;
    let corners = [
        (pos2(rect.left() + r, rect.top() + r), std::f32::consts::PI, std::f32::consts::FRAC_PI_2 * 3.0),
        (pos2(rect.right() - r, rect.top() + r), std::f32::consts::FRAC_PI_2 * 3.0, std::f32::consts::TAU),
        (pos2(rect.right() - r, rect.bottom() - r), 0.0, std::f32::consts::FRAC_PI_2),
        (pos2(rect.left() + r, rect.bottom() - r), std::f32::consts::FRAC_PI_2, std::f32::consts::PI),
    ];
    for (c, a0, a1) in corners {
        for i in 0..=SEG {
            let a = a0 + (a1 - a0) * (i as f32 / SEG as f32);
            out.push(pos2(c.x + a.cos() * r, c.y + a.sin() * r));
        }
    }
}

pub fn paint_liquid_glass_panel(
    painter: &Painter,
    rect: Rect,
    radius: u8,
    base_alpha: u8,
    art_tint: Color32,
    draw_shadow: bool,
) {
    let cr = CornerRadius::same(radius);
    let r = radius as f32;

    if draw_shadow {
        soft_shadow(painter, rect, r, 24.0, 0.36);
        let aura = egui::epaint::Shadow {
            offset: [0, 4],
            blur: 32,
            spread: 0,
            color: with_alpha(art_tint, 0.14),
        };
        painter.add(aura.as_shape(rect, cr));
    }

    painter.rect_filled(rect, cr, Color32::from_rgba_unmultiplied(11, 12, 18, base_alpha));

    // Triangle fan along rounded perimeter for corner artwork refraction + top sheen
    let mut ring = Vec::with_capacity(28);
    push_rounded_perimeter(rect.shrink(0.5), (r - 0.5).max(0.0), &mut ring);
    if ring.len() >= 3 {
        let mut mesh = Mesh::default();
        mesh.colored_vertex(rect.center(), glass(0.015));
        let w = rect.width().max(1.0);
        let h = rect.height().max(1.0);
        let tint_rgb = [art_tint.r() as f32, art_tint.g() as f32, art_tint.b() as f32];
        for &pt in &ring {
            let nx = ((pt.x - rect.left()) / w).clamp(0.0, 1.0);
            let ny = ((pt.y - rect.top()) / h).clamp(0.0, 1.0);
            let corner = ((1.0 - nx * 0.95) * (1.0 - ny * 1.15)).clamp(0.0, 1.0).powi(2);
            let top_sheen = (1.0 - ny * 2.2).clamp(0.0, 1.0) * 0.055;
            let bottom_shade = ((ny - 0.55) / 0.45).clamp(0.0, 1.0) * 0.10;
            let alpha_tint = corner * 0.15;
            let rr = (tint_rgb[0] * alpha_tint + 255.0 * top_sheen).clamp(0.0, 255.0) as u8;
            let gg = (tint_rgb[1] * alpha_tint + 255.0 * top_sheen).clamp(0.0, 255.0) as u8;
            let bb = (tint_rgb[2] * alpha_tint + 255.0 * top_sheen).clamp(0.0, 255.0) as u8;
            let aa = ((alpha_tint + top_sheen + bottom_shade) * 255.0).clamp(0.0, 255.0) as u8;
            mesh.colored_vertex(pt, Color32::from_rgba_unmultiplied(rr, gg, bb, aa));
        }
        let n = ring.len() as u32;
        for i in 0..n {
            mesh.add_triangle(0, 1 + i, 1 + ((i + 1) % n));
        }
        painter.add(Shape::mesh(mesh));
    }

    painter.rect_stroke(rect, cr, Stroke::new(1.0_f32, glass(0.13)), StrokeKind::Inside);
    if rect.width() > r * 2.2 {
        painter.line_segment(
            [pos2(rect.left() + r, rect.top() + 1.0), pos2(rect.right() - r, rect.top() + 1.0)],
            Stroke::new(1.0_f32, glass(0.22)),
        );
    }
}
```
