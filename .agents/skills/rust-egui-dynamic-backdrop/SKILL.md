---
name: rust-egui-dynamic-backdrop
description: "Zero-GLSL CPU-rasterized animated cover-color backdrop and fast k-means 3-color palette extraction in Rust egui."
when_to_use: "When building Rust egui media players or desktop apps with dynamic artwork-extracted ambient backdrops."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
version: 1.0.0
---

# Rust egui Dynamic Backdrop & K-Means Palette

Render a smooth, drifting 3-color mesh background behind Liquid Glass panels using a reused `64×48` bilinear GPU texture (~12 KB RAM, ~20 µs per upload, zero GLSL shader compiler overhead).

## When to Activate

- Building a music/video/photo app in Rust `egui` that adapts its background to active artwork.
- Extracting a 3-color palette (`dominant`, `secondary`, `tertiary`) and a vivid UI accent color from cover art.
- Needing an ambient gradient backdrop without writing custom OpenGL/WGSL fragment shaders.

## Procedure

1. **Extract 3-color palettes on background decode (`extract_artwork_palette`)**:
   - Subsample up to ~900 opaque pixels (`luma` between `18.0` and `240.0`), preferring colorful pixels (`max_c - min_c >= 22.0`).
   - Run 6-iteration `K = 3` k-means clustering, sort clusters by pixel count, enforce minimum Euclidean RGB separation (`rgb_dist_sq >= 900.0` / `700.0`) so monochrome covers still yield 3 distinct hues, and boost dark/muted colors via `ensure_visible_color`.
   - Separately compute a chroma-weighted single UI `accent` via `extract_accent_color`.
   - Reference implementation: [backdrop-and-kmeans.md](./references/backdrop-and-kmeans.md).

2. **Rasterize and crossfade `DynamicBackdrop`**:
   - Maintain current and target `[FloatRgb; 3]` palettes so switching items crossfades smoothly (`CROSSFADE_SECS = 0.85`).
   - Cap texture uploads to `UPLOAD_INTERVAL_SECS = 0.058` (~17 fps when `animated == true`), or freeze `t = 0.0` for `StaticCover` mode.
   - Evaluate 3 drifting radial quartic-bell blobs (`26s`, `32s`, `29s` periods) over a `64×48` buffer, multiply by a radial midnight vignette, and add deterministic hash dithering (`±0.6/255`) to eliminate 8-bit dark banding.
   - Upload via `TextureHandle::set(..., TextureOptions::LINEAR)` and draw stretched over `screen` with `painter.image(...)`.

3. **Provide lightweight fallback & tray release**:
   - Offer `ambient_backdrop` (two `Mesh` radial glows + vertical shade gradient) for ultra-low-CPU mode.
   - Call `DynamicBackdrop::release_texture()` when minimizing/hiding the window to free GPU texture memory.

## Verification

- Add unit tests verifying `DynamicBackdrop::rasterize` produces valid non-NaN pixels and `extract_artwork_palette` returns distinct colors for both colorful and monochrome test images.
- Confirm `paint()` returns `true` only while crossfading so the caller can pace `request_repaint_after(Duration::from_millis(33))` during transitions and `66ms` (or `Wait`) otherwise.
