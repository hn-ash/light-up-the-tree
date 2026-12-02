# Light Up the Tree

A Christmas workshop app for Arduino UNO Q, a USB webcam and Modulino Pixels.
Show one of four hand poses to change the lights. The upside-down UNO Q matrix
shows a correctly oriented bow or scrolls **OH OH OHHH!!**.

The active model is the Edge Impulse Object Detection model selected in Arduino
App Lab (`ei-model-1178539-1`), from project 1178539. App Lab supplies the model
to its Object Detection brick, which the app calls for live inference. The repo
also includes a Linux AARCH64 `.eim` at `data/model/gestures.eim` as a standalone
backup. The [Edge Impulse deployment page](https://studio.edgeimpulse.com/studio/1178539/impulse/1/deployment)
is the source for future model updates; import/select the updated model in App
Lab before using it here.

| Pose | Edge Impulse label | Eight Modulino LEDs | UNO Q matrix |
|---|---|---|---|
| Open palm | `open_palm` | Red/green chase | Gently pulsing blue bow |
| Peace sign | `peace` | Blue/white snow sparkles | Twinkling blue bow |
| Thumbs up | `thumbs_up` | Rainbow | Blue bow with a traveling shimmer |
| Fist | `fist` | Red breathing effect | `OH OH OHHH!!` |
| No hand / other pose | `background` | Dim warm idle after a short delay | Steady blue bow |

UNO Q's matrix LEDs are fixed blue. The bow follows each theme using brightness
and animation; the Modulino LEDs supply the changing colors.

## The connection

### Moving between Wi-Fi networks

Join the UNO Q and laptop to the same Wi-Fi network, then open the dashboard at
`http://<board-hostname>.local:7000`. The board advertises `<board-hostname>.local` with mDNS; I
verified dashboard access this way on 2026-12-01. This stable name avoids
relying on a DHCP address that may change between networks. The SSH key stays
on the board, so SSH can use `ssh arduino@<board-hostname>.local` too. On the first SSH
connection by hostname, verify and accept the board's host key when prompted.

Configure each new Wi-Fi network on the UNO Q. Both devices must be allowed to
communicate locally. If `<board-hostname>.local` does not resolve, use Arduino App Lab's
board discovery or the router's connected-device list to find the current
address, then open `http://<board-ip>:7000`. Guest networks may block mDNS or
device-to-device traffic; use a network that allows local devices to communicate.
No fixed board IP is needed.

The camera and Edge Impulse model stay on the UNO Q when only Wi-Fi changes.
The currently verified camera path is `/dev/video2`; re-run camera discovery
if you change the camera or USB hub arrangement.

For development with the laptop's VPN connected, connect both UNO Q and the USB
webcam to the laptop. Forward `tcp:8767` to `tcp:7000` using ADB. Keep
`camera_device` empty (or `"browser"`), open `http://localhost:8767` in Chrome/Edge,
press **Use computer camera**, allow camera access and select **USB Webcam**.
The browser sends images to the app on UNO Q through USB forwarding. Keep that
tab open. The displayed square is returned by UNO Q and is the same crop used
for saved photos and inference. Only **Capture** saves photos; live images remain
in memory. Stopping the camera also stops recognition.

For the final standalone tree, verify and configure a camera directly on UNO Q:

```text
USB webcam ── USB-A ── USB-C hub ── attached USB-C lead ── UNO Q USB-C
Power adapter ── hub USB-C PD input (use the hub's PD/input port)
UNO Q Qwiic connector ── short Qwiic cable ── Modulino Pixels
```

The app manifest selects the WebUI and Object Detection bricks. The Python
runtime calls App Lab's selected model, maps its Christmas effect labels onto
the four poses, and enables live mode only when the model and camera are ready.

The camera faces the participant. The computer accesses UNO Q over its working
network/SSH connection. Use a suitable power adapter and hub power arrangement
for UNO Q; verify the hub's port labels. The Modulino needs its Qwiic connection,
not a USB connection. No speaker is required: the phrase scrolls on the matrix.

## Bring-up order

Follow [the board setup guide](docs/board-setup.md), then
[the training guide](docs/edge-impulse-training.md). Work one verified step at a
time: board identity → camera → lights → photos → training → deployment → live
gestures. Don't replace a camera path with `/dev/video0` without checking it.

1. Discover UNO Q and its active app before changing anything.
2. Copy this app to a new folder in `~/ArduinoApps` and select the discovered
   webcam in `settings.json`.
3. Start it using Arduino App Lab or `arduino-app-cli` and open its WebUI.
4. Test every light effect. Model absence does not prevent manual light tests.
5. Capture photos in **Teach your tree**. Separate capture sessions keep the
   training and testing sets apart.
6. For a new model, annotate the hands in Edge Impulse and train/test the
   detector. The dashboard photo ZIP has no bounding-box annotations.
7. Import/select the updated Edge Impulse model in App Lab's Object Detection
   brick, update its model reference in `app.yaml`, and restart the app before
   choosing **Start gesture recognition**.

Participants use the dashboard and Edge Impulse Studio; they do not write code.
The facilitator provisions this application and dependencies beforehand. Model
training happens in Edge Impulse Studio. Inference runs on UNO Q; camera images
come from the selected computer camera or a verified camera attached to UNO Q.
No NPU acceleration is claimed.

## How the app behaves

- The selected model must report a gesture with at least 60% confidence and a
  15-point lead. A pose must remain recognized for 350 ms.
- Each recognized pose plays one full light sequence. Gesture inference pauses
  during playback, then waits for a confident background reading. Lower your
  hand to arm the next gesture.
- Manual buttons run for ten seconds. The microcontroller returns to idle three
  seconds after Linux stops sending its heartbeat.
- The microcontroller animates independently. Missing heartbeats return it to
  idle in three seconds, even if Linux inference hangs.
- Both bow and scrolling text rotate 180 degrees. To change physical orientation
  later, adjust `ROTATE_MATRIX_180` in `sketch/sketch.ino` and recompile.
- The GUI reports camera/model/hardware readiness. Hover a status chip for the
  exact error. A missing model never falls back to fake inference.

## Files

- `python/`: capture, inference, filtering, WebUI endpoints, MCU bridge.
- `assets/`: offline-capable workshop dashboard, no external fonts or CDN scripts.
- `sketch/`: firmware, pure renderer, library profile.
- `tools/discover.sh`: read-only device discovery.
- `tools/upload_dataset.py`: session-aware ingestion; prompts privately for a key.
- `data/dataset/`: created at runtime for explicitly captured photos. The
  bundled `data/model/gestures.eim` is a standalone backup model.
- `tests/`: behavior tests. They do not establish physical hardware operation.

## Local developer checks

Use a Python environment with numpy, OpenCV, FastAPI and an HTTP test client:

```sh
python -m unittest discover -s tests -v
c++ -std=c++17 -Wall -Wextra -Werror tests/test_firmware.cpp -o test-firmware
./test-firmware
```

`python tools/preview.py` serves a local dashboard preview on port 8766. It does
not open the laptop's webcam, connect to hardware, or simulate model results.

## References checked during implementation

- [Arduino App format](https://github.com/arduino/arduino-app-cli/blob/main/docs/app-specification.md)
- [Arduino camera-to-MCU example](https://github.com/arduino/app-bricks-examples/tree/main/core-and-foundational/09-computer-vision/03-image-classification-trigger)
- [Modulino library](https://github.com/arduino-libraries/Modulino)
- [UNO Q matrix implementation](https://github.com/arduino/ArduinoCore-zephyr/blob/main/libraries/Arduino_LED_Matrix/src/Arduino_LED_Matrix.h)
- [Edge Impulse Linux Python SDK](https://github.com/edgeimpulse/linux-sdk-python)

Arduino reference snapshots: app-bricks-py
`953a61722a49b0f1c03f75578e23ced37a10afe1`; app-bricks-examples
`89dd03f82547fff0e0e0f2f965c4725587507332`. Reconcile with installed UNO Q versions
during discovery; source review is not proof that this board has those APIs.
