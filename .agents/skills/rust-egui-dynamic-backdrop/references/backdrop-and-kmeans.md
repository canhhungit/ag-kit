# Dynamic Backdrop & K-Means Palette Reference

## 1. Lightweight 6-Iteration K-Means Palette Extraction

```rust
use egui::{Color32, ColorImage};

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct ArtworkPalette {
    pub dominant: Color32,
    pub secondary: Color32,
    pub tertiary: Color32,
}

impl ArtworkPalette {
    pub const fn idle() -> Self {
        Self {
            dominant: Color32::from_rgb(255, 95, 22),
            secondary: Color32::from_rgb(99, 102, 241),
            tertiary: Color32::from_rgb(236, 72, 153),
        }
    }
}

fn perceived_luma(c: [f32; 3]) -> f32 {
    0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
}

fn rgb_dist_sq(a: [f32; 3], b: [f32; 3]) -> f32 {
    let (dr, dg, db) = (a[0] - b[0], a[1] - b[1], a[2] - b[2]);
    dr * dr + dg * dg + db * db
}

fn ensure_visible_color(mut c: [f32; 3]) -> Color32 {
    let luma = perceived_luma(c);
    if luma < 32.0 {
        let scale = (62.0 / luma.max(4.0)).min(4.0);
        c = [(c[0] * scale).min(255.0), (c[1] * scale).min(255.0), (c[2] * scale).min(255.0)];
    }
    let avg = (c[0] + c[1] + c[2]) / 3.0;
    for ch in &mut c {
        *ch = (avg + (*ch - avg) * 1.18).clamp(0.0, 255.0);
    }
    Color32::from_rgb(c[0].round() as u8, c[1].round() as u8, c[2].round() as u8)
}

pub fn extract_artwork_palette(img: &ColorImage) -> ArtworkPalette {
    if img.pixels.is_empty() {
        return ArtworkPalette::idle();
    }
    let step = (img.pixels.len() / 900).max(1);
    let mut colorful = Vec::with_capacity(900);
    let mut fallback = Vec::with_capacity(900);
    for px in img.pixels.iter().step_by(step) {
        if px.a() < 128 { continue; }
        let rgb = [px.r() as f32, px.g() as f32, px.b() as f32];
        let luma = perceived_luma(rgb);
        if luma > 18.0 && luma < 240.0 {
            fallback.push(rgb);
            if rgb[0].max(rgb[1]).max(rgb[2]) - rgb[0].min(rgb[1]).min(rgb[2]) >= 22.0 {
                colorful.push(rgb);
            }
        }
    }
    let samples = if colorful.len() >= 18 { &colorful } else if fallback.len() >= 9 { &fallback } else { return ArtworkPalette::idle(); };

    const K: usize = 3;
    let n = samples.len();
    let mut centroids = [samples[0], samples[n / 3], samples[(2 * n) / 3]];
    let mut assignments = vec![0usize; n];
    for _ in 0..6 {
        let mut changed = false;
        let mut sums = [[0.0f32; 3]; K];
        let mut counts = [0usize; K];
        for (i, &p) in samples.iter().enumerate() {
            let mut best = 0;
            let mut best_d = f32::INFINITY;
            for (c, cent) in centroids.iter().enumerate() {
                let d = rgb_dist_sq(p, *cent);
                if d < best_d { best_d = d; best = c; }
            }
            if assignments[i] != best { assignments[i] = best; changed = true; }
            for k in 0..3 { sums[best][k] += p[k]; }
            counts[best] += 1;
        }
        for c in 0..K {
            if counts[c] > 0 {
                let inv = 1.0 / counts[c] as f32;
                centroids[c] = [sums[c][0] * inv, sums[c][1] * inv, sums[c][2] * inv];
            }
        }
        if !changed { break; }
    }

    let mut counts = [0usize; K];
    for &a in &assignments { counts[a] += 1; }
    let mut order = [0usize, 1, 2];
    order.sort_by(|&a, &b| counts[b].cmp(&counts[a]));
    let c0 = centroids[order[0]];
    let mut c1 = centroids[order[1]];
    let mut c2 = centroids[order[2]];
    if rgb_dist_sq(c0, c1) < 900.0 {
        c1 = [(c0[1]*0.65 + 48.0).min(255.0), (c0[2]*0.72 + 54.0).min(255.0), (c0[0]*0.55 + 95.0).min(255.0)];
    }
    if rgb_dist_sq(c0, c2) < 900.0 || rgb_dist_sq(c1, c2) < 700.0 {
        c2 = [(c0[2]*0.68 + 64.0).min(255.0), (c0[0]*0.52 + 40.0).min(255.0), (c0[1]*0.78 + 86.0).min(255.0)];
    }
    ArtworkPalette {
        dominant: ensure_visible_color(c0),
        secondary: ensure_visible_color(c1),
        tertiary: ensure_visible_color(c2),
    }
}
```

## 2. `64×48` Bilinear Drifting Backdrop Rasterizer

```rust
const TEX_W: usize = 64;
const TEX_H: usize = 48;

#[inline]
fn blob_weight(dx: f32, dy: f32, radius: f32) -> f32 {
    let dist = (dx * dx + dy * dy).sqrt() / radius;
    let falloff = (1.0 - dist).clamp(0.0, 1.0);
    let s = falloff * falloff * (3.0 - 2.0 * falloff);
    s * s
}
```

Rasterization loop combines 3 drifting blobs (`26s`, `32s`, `29s` periods), radial vignette (`clamp(0.32, 1.0)`), and deterministic spatial hash dithering (`((x * 73856093) ^ (y * 19349663)) & 0xff`) before calling `handle.set(ColorImage::new([TEX_W, TEX_H], pixels), TextureOptions::LINEAR)`.
