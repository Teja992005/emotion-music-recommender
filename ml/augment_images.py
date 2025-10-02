import os
from tensorflow.keras.preprocessing.image import ImageDataGenerator, img_to_array, load_img
from tqdm import tqdm
import shutil

# ======================
# Base folder where this script is located
# ======================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ======================
# Paths
# ======================
PROCESSED_DATA_PATH = os.path.join(BASE_DIR, "data/processed")
AUGMENTED_DATA_PATH = os.path.join(BASE_DIR, "data/augmented")

# ======================
# Emotions / Classes
# ======================
emotions = ["Angry", "Fear", "Happy", "Sad", "Surprise", "Neutral"]

# ======================
# Merge val into train if val exists
# ======================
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

# ======================
# Create directories for augmented images if they don't exist
# ======================
for split in ["train", "test"]:
    for emotion in emotions:
        os.makedirs(os.path.join(AUGMENTED_DATA_PATH, split, emotion), exist_ok=True)

# ======================
# Data augmentation configuration
# ======================
datagen = ImageDataGenerator(
    rotation_range=20,
    width_shift_range=0.1,
    height_shift_range=0.1,
    zoom_range=0.1,
    horizontal_flip=True,
    fill_mode='nearest'
)

# ======================
# Function to augment images
# ======================
def augment_images(src_folder, dest_folder, augment_count=5):
    img_list = os.listdir(src_folder)
    
    # Existing augmented images to avoid duplicates
    existing_aug = set(f for f in os.listdir(dest_folder) if f.startswith('aug'))
    
    for img_name in tqdm(img_list, desc=f"Augmenting {src_folder}"):
        img_base = os.path.splitext(img_name)[0]
        
        # Skip if augmented images already exist for this file
        if any(img_base in e for e in existing_aug):
            continue
        
        img_path = os.path.join(src_folder, img_name)
        try:
            img = load_img(img_path, color_mode='grayscale', target_size=(48, 48))
            x = img_to_array(img)
            x = x.reshape((1,) + x.shape)
            i = 0
            for batch in datagen.flow(
                x, batch_size=1, save_to_dir=dest_folder, save_prefix='aug', save_format='png'
            ):
                i += 1
                if i >= augment_count:
                    break
        except Exception as e:
            print(f"Skipping broken image {img_path}: {e}")

# ======================
# Apply augmentation to train and test sets
# ======================
for split in ["train", "test"]:
    for emotion in emotions:
        src = os.path.join(PROCESSED_DATA_PATH, split, emotion)
        dest = os.path.join(AUGMENTED_DATA_PATH, split, emotion)
        if os.path.exists(src):
            augment_images(src, dest, augment_count=5)

print("✅ Data augmentation complete!")
