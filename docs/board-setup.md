# Board setup — verify each stage before continuing

## 1. Establish the actual connection

Join the laptop and UNO Q to the same Wi-Fi. The board's mDNS hostname is
`<board-hostname>.local`; use `http://<board-hostname>.local:7000` for the dashboard and
`ssh arduino@<board-hostname>.local` for a terminal. The SSH key is stored on the board,
so a changing DHCP address does not require installing the key again. On the
first SSH connection by hostname, verify and accept the host key if prompted.

If `<board-hostname>.local` does not resolve, find the board's current address through
Arduino App Lab discovery or the Wi-Fi router's connected-device list. Use
`http://<board-ip>:7000` and `ssh arduino@<board-ip>` as the fallback. Some
guest Wi-Fi networks block mDNS or device-to-device connections. Join a network
that permits local communication if the dashboard cannot be reached.

Never paste passwords or private keys into chat. The hostname and address can
change between networks; the SSH key remains on the UNO Q.

USB access is an alternative that leaves the VPN connected. Confirm the serial
with `adb devices -l`, then enter `adb -s CONFIRMED_SERIAL shell`. Do not run Linux commands directly at
a Windows `C:\...>` prompt. To run the first check without opening an interactive
shell, use `adb -s CONFIRMED_SERIAL shell uname -a` from Windows.

The first read-only command inside the board's shell is:

```sh
uname -a
```

Then verify `/proc/device-tree/model`, OS, user, App CLI version and current
applications. `tools/discover.sh` contains these read-only checks and the USB
camera inventory. Inspect its output before installing dependencies or selecting
a camera node. Codec nodes are not necessarily webcam capture devices.

## 2. Verify the camera

For the current VPN-compatible setup, connect the webcam and UNO Q to the laptop.
After restoring USB ADB, run `adb -s CONFIRMED_SERIAL forward tcp:8767 tcp:7000`.
Keep `camera_device` empty or set it to `"browser"`. In Chrome/Edge at
`http://localhost:8767`, press **Use computer camera**, allow access and select
the USB webcam. Confirm the returned preview contains your hand before collecting
photos. Keep the tab open; **Stop camera** releases it. No photos are saved until
you choose **Capture**. A second tab cannot replace an active stream.

If using the webcam hub directly on UNO Q instead:

Use `v4l2-ctl --list-devices`, inspect `/dev/v4l/by-id/` and choose the webcam's
capture interface. Then run `v4l2-ctl --device THE_CONFIRMED_DEVICE --all` and
`--list-formats-ext`. Prefer a persistent `/dev/v4l/by-id/...-video-index0` path
only when the capabilities identify it as the actual capture interface.

The app requests MJPEG at 640×480 and 15 fps, then shows a center square crop.
If the webcam cannot supply that format, inspect supported modes and adapt the
settings in `python/vision.py` before proceeding. No webcam dimensions or lens
orientation can establish the correct Linux capture node.

## 3. Copy and configure the app

Copy the `light-up-the-tree` folder to a new folder under `~/ArduinoApps` using
SCP, or import its ZIP with Arduino App Lab. Preserve any existing application
and note its path so it can be restarted later.

In `settings.json`, use `"browser"` (or empty) for a computer camera, or set
`camera_device` to the **verified** device path for a camera attached to UNO Q.
The active model source is App Lab's Object Detection brick
(`model_source: "app_brick_object_detection"`). `app.yaml` selects
`ei-model-1178539-1` from Edge Impulse project 1178539. The bundled
`data/model/gestures.eim` remains available as a standalone backup: to use it,
change `model_source` to `"eim"`, ensure the file is executable, and restart.

Read the installed CLI's help first. Current upstream syntax is:

```sh
arduino-app-cli app start "$HOME/ArduinoApps/light-up-the-tree"
```

This compiles/uploads the sketch and starts the Python app. It uses the board's
Arduino Zephyr core and installs the Modulino library through `sketch.yaml`.
Starting a new app may replace the running MCU sketch; stop the existing app
deliberately after saving its location. Do not run two apps that own the camera
or the `tree_set_pattern` RPC at once.

App Lab provides OpenCV, numpy, FastAPI, WebUI and Bridge in its Python runtime;
`python/requirements.txt` adds the pinned Edge Impulse SDK. Verify those imports
inside the app container, not just in host Debian. If the board image lacks
the documented APIs, adapt to its installed version before updating the system.

Open `http://<board-hostname>.local:7000` when laptop and UNO Q share a network that permits
local device discovery. Otherwise use the board's current IP and the published
WebUI port (normally 7000), or SSH forwarding if the network blocks local access.

## 4. Check lights before AI

With Pixels plugged into UNO Q's Qwiic connector:

1. Verify the hardware indicator is ready. If it reports Pixels missing, inspect
   the connector and power; reseat cables with board power disconnected.
2. Press each of the four buttons. Observe all eight LEDs, and confirm that the
   fist effect scrolls `OH OH OHHH!!` in readable orientation.
3. Press **Return to bow**. Confirm the ribbon tails point down on the mounted
   board. Software rotation is already enabled.
4. Let a test expire after ten seconds. Stop the Python app while an effect is
   running; the MCU must return to the bow/idle within three seconds.
5. Confirm that the mounted camera preview includes the participant's whole hand.

These are physical acceptance checks. Local tests cannot confirm them.

## 5. Capture and deploy

Continue with `edge-impulse-training.md`. Confirm App Lab has the intended
Edge Impulse model selected for the Object Detection brick, restart the
application, and confirm the model indicator reports project `1178539`. The
bundled `.eim` backup needs execute permission only when you switch
`model_source` to `"eim"`.

## If a stage fails

| Symptom | Next check |
|---|---|
| SSH times out | Actual board IP, network and existing working SSH command |
| Camera unavailable | Capture capabilities, permissions, competing camera app |
| MCU RPC fails | Sketch compile/upload log, router service, matching app runtime |
| Pixels missing | Qwiic connector, Modulino detection, board power |
| Model missing | App Lab Object Detection model is selected and available to this app |
| Model rejected | Gesture labels and class aliases documented in `edge-impulse-training.md` |
| Model timeout | App Lab model availability and app logs; if using the backup, check its Linux AARCH64 target and execute permission |
| Photos work, poor recognition | Full hand in crop; varied backgrounds/people; test-set confusion matrix |
| Flickering pattern | Data diversity and threshold/margin; do not lower confidence blindly |

Keep a known working model and a backup copy of the prior app. Enable automatic
startup only after live checks and a sustained run pass; no system service is
installed by this source package.
