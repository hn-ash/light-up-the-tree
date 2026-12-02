# Light Up the Tree implementation plan

**Goal:** Camera gestures control four Christmas light effects and an inverted
UNO Q matrix through the Edge Impulse Object Detection model selected in App Lab.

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
- [x] Add an isolated worker for the App Lab Object Detection brick and retain a
  bundled Linux AARCH64 `.eim` as a manually selected backup.
- [x] Deploy and verify the bundled model on the board before switching the
  repository configuration to App Lab's model brick.
- [x] Confirm camera readiness, model output and hardware readiness on the board.
- [x] Connect and verify the actual camera at `/dev/video2`.
- [ ] Select/install the App Lab Edge Impulse Object Detection model for this
  app and verify that this active model source starts on UNO Q.
- [ ] Capture real training/test photos with the user, train in their Edge
  Impulse project, deploy the model and verify each gesture on physical LEDs.

The App Lab model selection must be confirmed on the board. Gesture capture and
physical gesture-by-gesture verification also remain; background predictions
alone do not prove hand-pose accuracy.
