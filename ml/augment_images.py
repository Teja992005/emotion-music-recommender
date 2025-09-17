import os
from tensorflow.keras.preprocessing.image import ImageDataGenerator, img_to_array, load_img
from tqdm import tqdm  # progress bar

# Paths
PROCESSED_DATA_PATH = "ml/data/processed"
AUGMENTED_DATA_PATH = "ml/data/augmented"

# Emotions
emotions = ["Angry", "Disgust", "Fear", "Happy", "Sad", "Surprise", "Neutral"]

# Create directories for augmented images
for split in ["train", "test"]:
    for emotion in emotions:
        os.makedirs(os.path.join(AUGMENTED_DATA_PATH, split, emotion), exist_ok=True)

# Data augmentation configuration
datagen = ImageDataGenerator(
    rotation_range=20,
    width_shift_range=0.1,
    height_shift_range=0.1,
    zoom_range=0.1,
    horizontal_flip=True,
    fill_mode='nearest'
)

# Function to augment images
def augment_images(src_folder, dest_folder, augment_count=5):
    img_list = os.listdir(src_folder)
    for img_name in tqdm(img_list, desc=f"Augmenting {src_folder}"):
        img_path = os.path.join(src_folder, img_name)
        try:
            img = load_img(img_path, color_mode='grayscale', target_size=(48, 48))
            x = img_to_array(img)
            x = x.reshape((1,) + x.shape)
            i = 0
            for batch in datagen.flow(x, batch_size=1, save_to_dir=dest_folder, save_prefix='aug', save_format='png'):
                i += 1
                if i >= augment_count:
                    break
        except Exception as e:
            print(f"Skipping broken image {img_path}: {e}")

# Apply augmentation to train and test sets
for split in ["train", "test"]:
    for emotion in emotions:
        src = os.path.join(PROCESSED_DATA_PATH, split, emotion)
        dest = os.path.join(AUGMENTED_DATA_PATH, split, emotion)
        if os.path.exists(src):
            augment_images(src, dest, augment_count=5)

print("✅ Data augmentation complete!")