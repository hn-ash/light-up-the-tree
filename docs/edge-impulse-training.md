# Train and deploy the Light Up the Tree detector

The UNO Q app includes the Linux AARCH64 Edge Impulse model exported from project **1178539**, impulse 1. Open the [Deployment page](https://studio.edgeimpulse.com/studio/1178539/impulse/1/deployment). The repository stores the current executable at `data/model/gestures.eim`; live inference uses that file directly through the Edge Impulse Linux SDK.

## Gesture labels

The detector labels map to the light effects as follows:

| Edge Impulse label | Pose accepted by the app | Effect |
|---|---|---|
| `Christmas classic` | `open_palm` | Red and green |
| `Let it snow` | `peace` | Blue and white |
| `Holiday party` | `thumbs_up` | Rainbow |
| `OH OH OHHH!!` | `fist` | Red pulse and scrolling words |
| `unknown` | `background` | No gesture |

The app also accepts the five canonical labels used in its **Teach your tree** capture tab: `open_palm`, `peace`, `thumbs_up`, `fist`, and `background`.

## Improve the training data

Object detection needs a bounding box around each visible hand. The dashboard photo ZIP contains labeled images but no bounding-box annotations, so annotate the hands in Edge Impulse Studio before using those images to train this detector.

Use varied examples for each pose: different people, hand sizes, distances, rotations, sleeves, room backgrounds and lighting. Keep the hand fully visible in most images; include partial or edge-of-frame hands if those situations matter at the workshop. Draw a box around the whole visible hand consistently. Include empty-scene images with no boxes; use `unknown` boxes only for unrelated objects or poses you want rejected.

Keep test images separate from training images. Capture the test set in different sessions, ideally with people and backgrounds not used for training. Review the confusion matrix and held-out images, especially thumbs-up versus fist and each gesture versus `unknown`. Add examples for confused classes, then retrain and compare against the same test set.

## Deploy to UNO Q

1. Keep the project's Object Detection impulse and input settings consistent with the current model. Train, then review Model testing.
2. In Studio's Deployment page, build a Linux AARCH64 `.eim`.
3. Replace `data/model/gestures.eim` with the downloaded executable. Preserve the repository path and filename.
4. On UNO Q, ensure the file is executable (`chmod +x data/model/gestures.eim`), then restart **Light Up the Tree**.
5. Check `/api/status`; the model should report project `1178539` before enabling live recognition.

The `.eim` is committed with the source, so a fresh clone does not need App Lab's Object Detection model selection. Do not commit Edge Impulse API keys or raw training images.
