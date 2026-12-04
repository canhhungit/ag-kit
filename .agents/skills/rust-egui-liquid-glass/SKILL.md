---
name: rust-egui-liquid-glass
description: "Liquid Glass translucent dark UI themes, specular glass panels, micro-animations, and low-RAM system font loading in pure Rust egui."
when_to_use: "When styling Rust egui desktop UIs with translucent glass panels, spring hover/press animations, or dynamic accent themes."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
version: 1.0.0
---

# Rust egui Liquid Glass UI

Apply the MotlySCL Liquid Glass design system to pure-Rust `egui` applications (`egui 0.33+`) without external shaders or web views.

## When to Activate

- Creating a dark translucent / glassmorphism desktop UI in Rust (`egui`).
- Adding specular glass panels (`20px`), frosted cards (`14px`), and rounded rows (`11px`).
- Implementing spring-animated pill buttons, chip toggles, or smooth color interpolation.
- Reducing `egui` memory footprint by replacing built-in TTF font buffers with OS system fonts.

## Procedure

1. **Set up the theme tokens and system fonts (`theme.rs`)**:
   - Define the smoked palette (`BG_BASE = rgb(8, 9, 13)`, `GLASS_MODAL = rgba(18, 19, 26, 238)`, `GLASS_INPUT = rgba(255, 255, 255, 16)`), corner radii (`20`, `14`, `11`), and color helpers (`glass`, `shade`, `with_alpha`, `lerp_color`).
   - Use `lerp_color` with exact target snapping (`diff.abs() <= 1`) so animated `Color32` transitions never stall on `u8` rounding.
   - In `apply_theme(ctx)`, set `visuals.panel_fill = Color32::TRANSPARENT` so underlying backdrops shine through, set floating slim scrollbars (`bar_width = 5.0`, `floating = true`), and call `load_system_fonts(ctx)` to drop unused built-in TTF buffers (`defs.font_data.retain(...)`) for ~4–15 MB RAM savings.
   - Reference implementation: [theme-and-widgets.md](./references/theme-and-widgets.md).

2. **Render Liquid Glass surfaces (`widgets.rs`)**:
   - For major floating islands (sidebar, main pane, player bar), call `paint_liquid_glass_panel` using:
     1. Soft drop shadow + subtle artwork ambient halo.
     2. Smoked translucent fill (`Color32::from_rgba_unmultiplied(11, 12, 18, base_alpha)`).
     3. Rounded-perimeter triangle fan (`push_rounded_perimeter`) for corner artwork refraction and top specular fade with zero corner bleed.
     4. Crisp `1px` inner glass rim + bright top highlight chord (`glass(0.22)`).
   - For nested interactive items (settings blocks, active rows, dialogs), use `paint_liquid_glass_card` with hover interpolation (`anim_bool` + `ease_out_cubic`).

3. **Add spring micro-interactions**:
   - Compute button scale via `spring_scale(ctx, id, hovered, pressed)` (`+6%` hover lift, `-11%` press squeeze) and use `pill_button`, `chip_toggle`, and `toggle_switch` for uniform tactile controls.
   - Use `text_elided` (`TextWrapping::truncate_at_width`) inside fixed rows to prevent layout jitter.

## Verification

- Run `cargo check` and `cargo test` (include a test verifying `lerp_color` converges to the exact target `Color32`).
- Visually verify panels have no corner bleed on rounded edges (`RADIUS_PANEL = 20`) and text remains legible (`TEXT_PRIMARY` / `TEXT_SECONDARY`) over animated backdrops.
