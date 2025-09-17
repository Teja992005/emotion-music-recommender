import os

DATA_PATH = "ml/data/processed"
splits = ["train", "val", "test"]
emotions = ["Angry", "Disgust", "Fear", "Happy", "Sad", "Surprise", "Neutral"]

report = {}

for split in splits:
    report[split] = {}
    for emotion in emotions:
        folder = os.path.join(DATA_PATH, split, emotion)
        count = len(os.listdir(folder)) if os.path.exists(folder) else 0
        report[split][emotion] = count

# Print report
print("📊 Dataset Report:")
for split, counts in report.items():
    print(f"\n{split.upper()}:")
    for emotion, count in counts.items():
        print(f"  {emotion}: {count} images")

# Optionally save report
with open(os.path.join(DATA_PATH, "dataset_report.txt"), "w") as f:
    for split, counts in report.items():
        f.write(f"{split.upper()}:\n")
        for emotion, count in counts.items():
            f.write(f"  {emotion}: {count} images\n")
        f.write("\n")

print("\n✅ Dataset report saved to ml/data/processed/dataset_report.txt")
