import os
from collections import Counter

# ======================
# Paths
# ======================
DATASET_DIR = "ml/data/processed"
SPLITS = ["train", "val", "test"]
REPORT_FILE = "docs/dataset_report.md"

# ======================
# Count images per class
# ======================
def count_images(base_dir):
    """Counts images in each subdirectory (emotion) for each split."""
    counts = {}
    for split in SPLITS:
        split_dir = os.path.join(base_dir, split)
        split_counts = {}
        if os.path.exists(split_dir):
            for emotion in os.listdir(split_dir):
                emotion_dir = os.path.join(split_dir, emotion)
                if os.path.isdir(emotion_dir):
                    num_files = len([
                        f for f in os.listdir(emotion_dir)
                        if os.path.isfile(os.path.join(emotion_dir, f))
                    ])
                    split_counts[emotion] = num_files
        counts[split] = split_counts
    return counts

counts = count_images(DATASET_DIR)

# ======================
# Calculate Grand Totals
# ======================
# Use Counter to easily sum up the counts for each emotion across all splits.
grand_totals = Counter()
for split_counts in counts.values():
    grand_totals.update(split_counts)

# ======================
# Build Report
# ======================
os.makedirs("docs", exist_ok=True)

with open(REPORT_FILE, "w") as f:
    f.write("# Dataset Report\n\n")
    f.write("A complete summary of the image dataset used for the EmoTune project.\n\n")
    
    f.write("## Emotion Classes\n")
    f.write("- Angry\n- Fear\n- Happy\n- Sad\n- Surprise\n- Neutral\n\n")


    f.write("## Preprocessing Rules\n")
    f.write("- Grayscale conversion (1 channel)\n")
    f.write("- Resized to 48×48 pixels\n")
    f.write("- Normalized pixel values to the [0, 1] range\n")
    f.write("- Light augmentation applied only on the training set\n\n")

    f.write("## Image Counts by Split\n")
    f.write("This section details the distribution of images across the training, validation, and testing sets.\n\n")
    for split, split_counts in counts.items():
        f.write(f"### {split.capitalize()} Set\n")
        if split_counts:
            total = sum(split_counts.values())
            f.write(f"**Total: {total} images**\n\n")
            for emotion, num in sorted(split_counts.items()):
                if emotion == "Disgust":
                    continue
                f.write(f"- `{emotion}`: {num}\n")
        else:
            f.write("No images found for this set.\n")
        f.write("\n")
        
    f.write("---\n\n") # Add a horizontal rule for separation

    # --- NEW SECTION: GRAND TOTALS ---
    f.write("## Grand Totals (All Sets Combined)\n")
    f.write("This section shows the total number of images available for each emotion across the entire dataset.\n\n")
    if grand_totals:
        overall_total = sum(grand_totals.values())
        f.write(f"**Overall Total: {overall_total} images**\n\n")
        for emotion, num in sorted(grand_totals.items()):
            if emotion == "Disgust":
                continue
            f.write(f"- `{emotion}`: {num}\n")

    f.write("\n")

    f.write("## Notes on Quality & Balance\n")
    f.write("- The dataset now excludes the 'Disgust' class due to insufficient samples.\n")
    f.write("- Other classes are relatively balanced, though some minor differences may exist.\n")

    f.write("- This imbalance could affect model performance and may require techniques like class weighting or more targeted augmentation during training.\n")

print(f"✅ Dataset report with grand totals generated at {REPORT_FILE}")
