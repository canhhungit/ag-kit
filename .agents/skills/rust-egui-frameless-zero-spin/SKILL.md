---
name: rust-egui-frameless-zero-spin
description: "Zero-spin native OpenGL winit/glutin/egui_glow desktop runner (replacing eframe) with frameless titlebar, 8-way resize, and hide-to-tray."
when_to_use: "When building Rust egui desktop apps requiring 0% idle CPU, hide-to-tray RAM trimming, or custom frameless window chrome."
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
version: 1.0.0
---

# Rust egui Zero-Spin Runner & Frameless Titlebar

Replace `eframe` with a custom `winit` + `glutin` + `egui_glow` runner using strictly `ControlFlow::Wait` / `WaitUntil`, paired with an integrated frameless titlebar (`drag_area`, 8-way resize borders, pixel-snapped window controls).

## When to Activate

- Building a Rust `egui` desktop app where `eframe` causes high idle CPU or hidden-window `WM_PAINT` spin.
- Designing a frameless window (`with_decorations(false)`) with custom drag strip, double-click maximize, 8-way edge resizing, and top-right minimize/maximize/close controls.
- Needing GPU texture cleanup and working-set trimming when hiding a window to the system tray.

## Procedure

1. **Implement the zero-spin `winit` + `glutin` + `egui_glow` runner (`runner.rs`)**:
   - Enforce two invariants:
     1. Never use `ControlFlow::Poll` (`ControlFlow::Wait` or `ControlFlow::WaitUntil(when.max(now + 8ms))` only).
     2. When `window_hidden == true`, suppress all `request_repaint_callback` calls and ignore focus/move/redraw events so the event loop sleeps in the OS kernel.
   - Pre-clear the OpenGL framebuffer (`painter.clear(..., [0.03, 0.03, 0.05, 1.0])` + `swap_buffers()`) before `window.set_visible(true)` to eliminate the white startup flash.
   - On hide-to-tray (`enter_tray_mode`), free temporary GPU textures (`tex_manager().write().take_delta()` -> `painter.free_texture(id)`), `gl.flush()`, hide the window, and trim working set on Windows (`K32EmptyWorkingSet`).
   - **Drop order invariant**: Destroy `egui_glow::Painter` and release `gl_context` (`make_not_current`) before dropping the native `winit::Window`.
   - **Cross-platform safeguard**: Ensure `[target.'cfg(target_os = "macos")'.dependencies]` enables native CGL/NSOpenGL in `glutin`/`glutin-winit` (rather than `egl`-only), and only default `close_to_tray = true` when a tray icon is actually implemented for the target OS.
   - Reference implementation: [runner-and-titlebar.md](./references/runner-and-titlebar.md).

2. **Add the integrated frameless titlebar (`titlebar.rs`)**:
   - Reserve `right_controls_width(frameless)` in the top bar for the 3 custom buttons.
   - Register `drag_area(ui, rect, id_salt, frameless)` **before** interactive widgets inside the header so dragging triggers `ViewportCommand::StartDrag` and double-click toggles `ViewportCommand::Maximized`.
   - Call `handle_resize_edges(ctx, frameless)` for invisible 8-way resize hit zones (`EDGE = 5.0`, `CORNER = 14.0`, disabled when maximized).
   - Render `render_window_controls(ctx, frameless, ...)` in `egui::Order::Foreground` with pixel-snapped vector glyphs (`snap(pt)` using `1.0 / ctx.pixels_per_point()`).

3. **Apply intentional frame pacing in `update()`**:
   - Request `33ms` only while animating transitions/buffering, `66ms` for animated backdrops, `250ms` for slow playback timers, and nothing (`ControlFlow::Wait`) when idle/paused.

## Verification

- Verify `cargo check` across target platforms (`--target` if cross-compiling).
- Confirm idle CPU stays near `0%` when paused or hidden, and verify window dragging, double-click maximize, and all 8 resize edges work when `frameless = true`.
