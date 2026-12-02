# Light Up the Tree — design

Build requested 2026-11-28 for the 9 December GMS Christmas workshop.

## Experience

One person holds a static hand pose inside the camera's square preview:

| Training label | Gesture | Pixels | Matrix |
|---|---|---|---|
| open_palm | Open palm | Alternating red and green chase | Gently pulsing blue bow |
| peace | Two-finger peace sign | Blue and white snow sparkle | Twinkling blue bow |
| thumbs_up | Thumbs up | Moving rainbow | Traveling shimmer on blue bow |
| fist | Closed fist | Smooth red pulse | OH OH OHHH!! scrolling |
| background | No hand / other poses | Dim warm idle after the sequence | Bow |

The fifth class is a rejection class, not a fifth gesture. The requested text is
preserved literally. All matrix frames rotate 180 degrees. The fixed-blue matrix
uses its three-bit grayscale API (levels 0-7); lit bow pixels remain at least
level 2 so the ribbon stays recognizable throughout each theme's animation.
Idle uses a steady level-4 bow; scrolling text uses level 7.

## Architecture

Use an Arduino App Lab app (also startable via board SSH). Python captures a
verified USB camera through OpenCV, or accepts JPEG frames from a user-selected
computer camera in the dashboard. With the VPN on, ADB forwards localhost:8767
to UNO Q; camera images travel through this connection. A session lease prevents
two tabs mixing streams, a 256 KB upload limit bounds frame requests, and a
one-second freshness limit prevents stale images being used. Browser frames
remain in memory unless the user explicitly captures training/test photos.
The preview is mirrored for a selfie-style view; capture and inference retain
the original square camera frame. The active model is the Edge Impulse Object
Detection brick selected in App Lab from project 1178539. A Linux AARCH64 `.eim`
copy remains in the repository as a manually selected backup. No accelerator
claim is made.

The MCU sketch uses Arduino_RouterBridge, Arduino_LED_Matrix and Modulino.
Python sends a pattern number and heartbeat. The MCU independently animates
at 25 fps and returns to idle if heartbeats stop for 3 seconds. Animations do
not block RPC. Lighting remains at a conservative 25% default brightness.
Inference pauses for one full effect cycle, then waits for a confident
background result before accepting another pose.

A WebUI dashboard offers manual light tests, labeled image capture, dataset
download, model status and a deliberate live-inference switch. A missing model
never becomes simulated inference. Manual tests are clearly labeled.

## Data and reliability

Capture distinct training and test sessions; never randomly split neighboring
frames from one burst across both sets. Store session and label metadata.
Upload only explicitly captured images to the user's own Edge Impulse project.
Provide an uploader that prompts for a key without logging or saving it. No
account keys belong in source or browser assets.

Require confidence >=0.80, a lead of >=0.15 over the next class, and three
consecutive classifications spanning >=0.35 seconds. Reset candidates when
observations are ambiguous or discontinuous. Background and stale input return
to idle after a sequence. Camera loss, model failure and bridge errors are visible.

The alternative of bounding-box detection requires more annotation and is not
needed for one hand in a guided region. Pretrained gesture rules would avoid
training but would not meet the request to use a custom Edge Impulse model.

## Verification and current boundary

Test filtering, data split integrity, invalid input, image color order, rotation,
animation timing, runtime expiry, and HTTP contracts locally. Compile the sketch
for the discovered UNO Q core, then verify every effect physically before live
inference. A new held-out capture session and live venue-like lighting are
required for actual recognition quality claims.

Board hostnames, IP addresses, device serials and network policies are specific to each installation. Configure them locally and keep them out of published project files.
