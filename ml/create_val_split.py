import os
import shutil
import random

# Paths
PROCESSED_DATA_PATH = "ml/data/processed"
TRAIN_FOLDER = os.path.join(PROCESSED_DATA_PATH, "train")
VAL_FOLDER = os.path.join(PROCESSED_DATA_PATH, "val")

# Ensure val folder exists
emotions = ["Angry", "Disgust", "Fear", "Happy", "Sad", "Surprise", "Neutral"]
for emotion in emotions:
    os.makedirs(os.path.join(VAL_FOLDER, emotion), exist_ok=True)

# Split ratio for validation
val_ratio = 0.15  # 15% for validation

for emotion in emotions:
    src_folder = os.path.join(TRAIN_FOLDER, emotion)
    images = os.listdir(src_folder)
    random.shuffle(images)
    val_count = int(len(images) * val_ratio)

    val_images = images[:val_count]

    for img_name in val_images:
        src_path = os.path.join(src_folder, img_name)
        dest_path = os.path.join(VAL_FOLDER, emotion, img_name)
        shutil.move(src_path, dest_path)

print("✅ Validation set created and organized!")