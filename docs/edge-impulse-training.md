# Train and deploy the Light Up the Tree detector

The app uses the Object Detection model from Edge Impulse project **1178539**, impulse 1, selected in Arduino App Lab as `ei-model-1178539-1`. Open the [Deployment page](https://studio.edgeimpulse.com/studio/1178539/impulse/1/deployment) to manage the model. App Lab's Object Detection brick is the active inference source. The repository also stores a Linux AARCH64 `.eim` at `data/model/gestures.eim` for standalone use if App Lab model selection is unavailable.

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
2. Import/select the updated Edge Impulse model in Arduino App Lab's Object Detection brick. Keep the model reference in `app.yaml` aligned with the model selected for this app.
3. Restart **Light Up the Tree** and check `/api/status`; the model should report project `1178539` before enabling live recognition.

The committed `.eim` is a manual backup, not an automatic fallback. To use it, build a Linux AARCH64 deployment in Studio, replace `data/model/gestures.eim`, set `model_source` in `settings.json` to `"eim"`, ensure it is executable (`chmod +x data/model/gestures.eim`), and restart. Do not commit Edge Impulse API keys or raw training images.
