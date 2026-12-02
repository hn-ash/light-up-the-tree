# Train the Light Up the Tree object detector

The UNO Q app is configured for Edge Impulse project **1178539**, impulse 1. Open its [Deployment page](https://studio.edgeimpulse.com/studio/1178539/impulse/1/deployment). Arduino App Lab selects the `ei-model-1178539-1` Object Detection model, and the app calls the selected Object Detection brick.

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

Object detection needs a bounding box around each visible hand. The dashboard's photo ZIP contains labeled images but no bounding-box annotations, so it cannot be uploaded as object-detection data without annotating the hands in Edge Impulse Studio.

Use varied examples for each pose: different people, hand sizes, distances, rotations, sleeves, room backgrounds and lighting. Keep the hand fully visible in most images, and include a smaller set of partially occluded or edge-of-frame hands if those cases matter at the workshop. Draw the box around the whole visible hand consistently. Include empty-scene images with no boxes; include `unknown` boxes only for the unrelated objects or poses you want the model to reject.

Keep test images separate from training images. Capture the test set in different sessions, ideally with people and backgrounds not used for training. Review the confusion matrix and test images, especially thumbs-up versus fist and each gesture versus `unknown`. Add examples for the classes that are confused, then retrain and compare the same held-out set.

## Deploy to UNO Q

1. In Studio, keep the project's Object Detection learning block and input settings consistent with the current impulse. Train, then review Model testing before deploying.
2. Build a deployment suitable for Arduino App Lab/UNO Q on the Deployment page.
3. In App Lab, refresh or select the updated model for the app's Object Detection brick. The manifest currently points to `ei-model-1178539-1`.
4. Restart **Light Up the Tree**. Check `/api/status`; the model should report project `1178539` before live recognition is enabled.

This app uses the selected App Lab Object Detection model directly. It does not load `data/model/gestures.eim` while `model_source` is `app_brick_object_detection`.
