# Light Up the Tree implementation plan

**Goal:** Camera gestures control four Christmas light effects and an inverted
UNO Q matrix through a bundled Edge Impulse Object Detection model.

**Spec:** design.md. Execute inline; do not create agent chats or alter CAD.

**Stack:** Python, Arduino App Lab WebUI/Bridge, OpenCV, Edge Impulse Linux SDK,
Modulino and Arduino_LED_Matrix. The board version is a discovery gate.

- [x] Implement and unit-test the score filter, including uncertain input,
  background, interrupted observations and time expiry in `python/gestures.py`.
- [x] Implement capture/session storage, split isolation and a key-safe upload
  tool. Test invalid labels, repeated session splits and real JPEG persistence.
- [x] Implement RGB model inference with schema validation and a single camera
  capture path. Test preprocessing with colored fixtures.
- [x] Implement MCU rendering and watchdog, plus Python light dispatch. Verify
  frame rotation, text scroll and patterns with executable host tests where
  a compiler is available; require actual target compilation before deployment.
- [x] Wire the dashboard APIs and UI. Test HTTP errors, manual expiry, capture
  and live-mode prerequisites through real FastAPI handlers.
- [x] Write Edge Impulse training/deployment instructions and package the app.
- [x] Discover the real board over USB ADB, preserve existing apps, install this
  app's dependencies, compile and start the app. SSH is blocked by VPN routing.
- [x] Add theme-specific blue bow animations with grayscale brightness and
  verify the preserved outline, theme differences, rotation and scrolling text.
- [x] Add and locally test computer-camera streaming for the laptop/VPN setup.
- [x] Add an isolated worker for the bundled Linux AARCH64 Object Detection model.
- [x] Deploy the bundled model and current app configuration to the board.
- [x] Confirm camera readiness, model output and hardware readiness on the board.
- [x] Connect and verify the actual camera at `/dev/video2`.
- [ ] Capture real training/test photos with the user, train in their Edge
  Impulse project, deploy the model and verify each gesture on physical LEDs.

The final step still needs gesture data and physical gesture-by-gesture
verification; background predictions alone do not prove hand-pose accuracy.
