# Dataset Report

A complete summary of the image dataset used for the EmoTune project.

## Emotion Classes
- Angry
- Disgust
- Fear
- Happy
- Sad
- Surprise
- Neutral

## Preprocessing Rules
- Grayscale conversion (1 channel)
- Resized to 48×48 pixels
- Normalized pixel values to the [0, 1] range
- Light augmentation applied only on the training set

## Image Counts by Split
This section details the distribution of images across the training, validation, and testing sets.

### Train Set
**Total: 24406 images**

- `Angry`: 3396
- `Disgust`: 371
- `Fear`: 3483
- `Happy`: 6133
- `Neutral`: 4221
- `Sad`: 4106
- `Surprise`: 2696

### Val Set
**Total: 4303 images**

- `Angry`: 599
- `Disgust`: 65
- `Fear`: 614
- `Happy`: 1082
- `Neutral`: 744
- `Sad`: 724
- `Surprise`: 475

### Test Set
**Total: 7178 images**

- `Angry`: 958
- `Disgust`: 111
- `Fear`: 1024
- `Happy`: 1774
- `Neutral`: 1233
- `Sad`: 1247
- `Surprise`: 831

---

## Grand Totals (All Sets Combined)
This section shows the total number of images available for each emotion across the entire dataset.

**Overall Total: 35887 images**

- `Angry`: 4953
- `Disgust`: 547
- `Fear`: 5121
- `Happy`: 8989
- `Neutral`: 6198
- `Sad`: 6077
- `Surprise`: 4002

## Notes on Quality & Balance
- Based on the grand totals, the dataset has an imbalance. Classes like 'Happy' are well-represented, while 'Disgust' has significantly fewer samples.
- This imbalance could affect model performance and may require techniques like class weighting or more targeted augmentation during training.
