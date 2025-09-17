import os
from PIL import Image
import numpy as np

# Paths
RAW_DATA_PATH = "ml/data/raw"
PROCESSED_DATA_PATH = "ml/data/processed"

# Emotions (classes)
emotions = ["Angry", "Disgust", "Fear", "Happy", "Sad", "Surprise", "Neutral"]

# Create processed directories if they don't exist
for split in ["train", "test"]:
    for emotion in emotions:
        os.makedirs(os.path.join(PROCESSED_DATA_PATH, split, emotion), exist_ok=True)

# Function to preprocess images
def preprocess_image(img_path):
    img = Image.open(img_path).convert("L")  # convert to grayscale
    img = img.resize((48, 48))               # resize
    img_array = np.array(img) / 255.0        # normalize
    img = Image.fromarray(np.uint8(img_array * 255))  # convert back to Image to save
    return img

# Preprocess Train and Test folders
for split in ["Train", "Test"]:
    split_lower = split.lower()
    for emotion in emotions:
        src_folder = os.path.join(RAW_DATA_PATH, split, emotion)
        dest_folder = os.path.join(PROCESSED_DATA_PATH, split_lower, emotion)

        if not os.path.exists(src_folder):
            print(f"Source folder missing: {src_folder}")
            continue  # skip missing folders

        for img_name in os.listdir(src_folder):
            img_path = os.path.join(src_folder, img_name)
            try:
                processed_img = preprocess_image(img_path)
                if processed_img:
                    processed_img.save(os.path.join(dest_folder, img_name))
                    print(f"Processed: {img_path}")
            except Exception as e:
                print(f"Skipping broken image {img_path}: {e}")

print("Preprocessing complete!")