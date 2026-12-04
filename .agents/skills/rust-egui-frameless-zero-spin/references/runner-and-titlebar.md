# Zero-Spin Runner & Frameless Titlebar Reference

## 1. Zero-Spin `ControlFlow` & Startup Flash Prevention (`runner.rs`)

Key invariants for `MotlyRunner`:
- **No white flash**: Before `gl_state.window.set_visible(true)`, clear the GL surface and swap:
  ```rust
  let init_dims: [u32; 2] = gl_state.window.inner_size().into();
  if init_dims[0] > 0 && init_dims[1] > 0 {
      painter.clear(init_dims, [0.03, 0.03, 0.05, 1.0]);
      gl_state.swap_buffers();
  }
  gl_state.window.set_visible(true);
  ```
- **Repaint gating when hidden**:
  ```rust
  egui_ctx.set_request_repaint_callback(move |info| {
      if !hidden_repaint.load(Ordering::Acquire) {
          let when = Instant::now() + info.delay;
          let _ = proxy_repaint.send_event(RunnerEvent::RequestRepaint(when));
      }
  });
  ```
- **Safe `about_to_wait` pacing (never `ControlFlow::Poll`)**:
  ```rust
  if let Some(when) = st.next_repaint {
      let now = Instant::now();
      if when <= now {
          st.next_repaint = None;
          if !st.redraw_queued {
              st.redraw_queued = true;
              st.gl_state.window.request_redraw();
          }
          event_loop.set_control_flow(ControlFlow::Wait);
      } else {
          let target = when.max(now + Duration::from_millis(8));
          event_loop.set_control_flow(ControlFlow::WaitUntil(target));
      }
  } else {
      event_loop.set_control_flow(ControlFlow::Wait);
  }
  ```
- **Cross-platform `Cargo.toml` note**:
  - Windows uses `wgl`, Linux uses `glx`/`x11`/`wayland`/`egl`. On macOS, do not restrict `glutin`/`glutin-winit` solely to `features = ["egl"]`; allow CGL/NSOpenGL via macOS target features or default features.

## 2. Integrated Frameless Titlebar (`titlebar.rs`)

### Drag Strip & Double-Click Maximize
Register before clickable header controls:
```rust
pub fn drag_area(ui: &Ui, rect: Rect, id_salt: &str, frameless: bool) {
    if !frameless { return; }
    let resp = ui.interact(rect, Id::new(("tb_drag", id_salt)), Sense::click());
    let pressed_key = resp.id.with("pressed");
    let (pressed, down, dragging) = ui.input(|i| (
        i.pointer.primary_pressed(),
        i.pointer.primary_down(),
        i.pointer.is_decidedly_dragging(),
    ));
    if pressed {
        let here = resp.is_pointer_button_down_on();
        ui.ctx().data_mut(|d| d.insert_temp(pressed_key, here));
    } else if !down {
        ui.ctx().data_mut(|d| d.remove::<bool>(pressed_key));
    }
    if resp.double_clicked() {
        let max = ui.input(|i| i.viewport().maximized.unwrap_or(false));
        ui.ctx().send_viewport_cmd(ViewportCommand::Maximized(!max));
    } else if down
        && dragging
        && ui.ctx().data_mut(|d| d.remove_temp::<bool>(pressed_key)).unwrap_or(false)
    {
        ui.ctx().send_viewport_cmd(ViewportCommand::StartDrag);
    }
}
```

### Pixel-Snapped Window Control Glyphs
Snap icon centers to physical pixel boundaries so `1.1px` strokes stay razor-sharp at 100%, 125%, 150%, and 200% DPI:
```rust
let px = 1.0 / ctx.pixels_per_point();
let snap = |pt: Pos2| {
    pos2(
        (pt.x / px).round() * px + px * 0.5,
        (pt.y / px).round() * px + px * 0.5,
    )
};
```

### 8-Way Edge Resizing
Check pointer hover against `EDGE = 5.0` and `CORNER = 14.0` when `!maximized`, set `CursorIcon::Resize*`, and on `primary_pressed()` emit `ViewportCommand::BeginResize(dir)`.
