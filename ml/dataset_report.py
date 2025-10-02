import os
import csv
import shutil
import matplotlib.pyplot as plt

# Base directory: where this script is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Paths
RAW_DATA_PATH = os.path.join(BASE_DIR, "data/raw")
PROCESSED_DATA_PATH = os.path.join(BASE_DIR, "data/processed")
AUGMENTED_DATA_PATH = os.path.join(BASE_DIR, "data/augmented")
LOGS_DIR = os.path.join(BASE_DIR, "logs")  # logs inside current folder

os.makedirs(LOGS_DIR, exist_ok=True)

# Emotions / Classes
emotions = ["Angry", "Fear", "Happy", "Sad", "Surprise", "Neutral"]

# =========================
# Merge val into train for processed dataset
# =========================
for emotion in emotions:
    val_folder = os.path.join(PROCESSED_DATA_PATH, "val", emotion)
    train_folder = os.path.join(PROCESSED_DATA_PATH, "train", emotion)
    if os.path.exists(val_folder):
        os.makedirs(train_folder, exist_ok=True)
        for img_name in os.listdir(val_folder):
            src_path = os.path.join(val_folder, img_name)
            dst_path = os.path.join(train_folder, img_name)
            if not os.path.exists(dst_path):
                shutil.copy(src_path, dst_path)
        print(f"✅ Merged {val_folder} into {train_folder}")

# =========================
# Helper: count images in a folder
# =========================
def count_images(base_path):
    counts = {}
    for split in ["train", "test"]:
        counts[split] = {}
        for emotion in emotions:
            folder = os.path.join(base_path, split, emotion)
            counts[split][emotion] = len(os.listdir(folder)) if os.path.exists(folder) else 0
    return counts

# =========================
# Count images
# =========================
raw_counts = count_images(RAW_DATA_PATH)
processed_counts = count_images(PROCESSED_DATA_PATH)
augmented_counts = count_images(AUGMENTED_DATA_PATH)

# =========================
# Compute totals and percentages
# =========================
def compute_totals(counts):
    totals = {split: sum(counts[split].values()) for split in ["train", "test"]}
    total_images = totals["train"] + totals["test"]
    train_pct = (totals["train"] / total_images * 100) if total_images else 0
    test_pct = (totals["test"] / total_images * 100) if total_images else 0
    return totals, train_pct, test_pct

raw_totals, raw_train_pct, raw_test_pct = compute_totals(raw_counts)
processed_totals, proc_train_pct, proc_test_pct = compute_totals(processed_counts)
aug_totals, aug_train_pct, aug_test_pct = compute_totals(augmented_counts)

# =========================
# Save report to CSV (overwrite existing)
# =========================
report_file = os.path.join(LOGS_DIR, "dataset_report.csv")
with open(report_file, mode="w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Dataset", "Split", "Emotion", "Count"])
    
    for dataset_name, dataset_counts in zip(
        ["Raw", "Processed", "Augmented"], [raw_counts, processed_counts, augmented_counts]
    ):
        for split in ["train", "test"]:
            for emotion in emotions:
                writer.writerow([dataset_name, split, emotion, dataset_counts[split][emotion]])
    
    # Write totals
    writer.writerow([])
    writer.writerow(["Summary", "Split", "Total Images", "Percentage"])
    for name, totals, train_pct, test_pct in zip(
        ["Raw", "Processed", "Augmented"],
        [raw_totals, processed_totals, aug_totals],
        [raw_train_pct, proc_train_pct, aug_train_pct],
        [raw_test_pct, proc_test_pct, aug_test_pct]
    ):
        writer.writerow([name, "train", totals["train"], f"{train_pct:.2f}%"])
        writer.writerow([name, "test", totals["test"], f"{test_pct:.2f}%"])

print(f"✅ Dataset report saved as {report_file}")

# =========================
# Generate bar charts (overwrite existing PNGs)
# =========================
for dataset_name, dataset_counts in zip(["Raw", "Processed", "Augmented"], [raw_counts, processed_counts, augmented_counts]):
    for split in ["train", "test"]:
        counts_list = [dataset_counts[split][e] for e in emotions]
        plt.figure(figsize=(10,5))
        plt.bar(emotions, counts_list, color="skyblue")
        plt.title(f"{dataset_name} Dataset - {split.capitalize()} Split Image Counts")
        plt.ylabel("Number of Images")
        plt.savefig(os.path.join(LOGS_DIR, f"{dataset_name}_{split}_counts.png"))
        plt.close()

print(f"✅ Bar charts updated in {LOGS_DIR}")
