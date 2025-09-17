import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import datetime
import csv

from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
from sklearn.metrics import classification_report, confusion_matrix

# ======================
# Paths
# ======================
BASE_DIR = "ml/data/augmented"
MODEL_DIR = "ml"
LOGS_DIR = "ml/logs"

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# ======================
# Hyperparameters
# ======================
img_size = (48, 48)
batch_size = 64
epochs = 40  # more epochs since we’ll use early stopping
num_classes = 7  # Angry, Disgust, Fear, Happy, Sad, Surprise, Neutral

# ======================
# Data Generators
# ======================
train_datagen = ImageDataGenerator(
    rescale=1.0/255,
    validation_split=0.2,
    rotation_range=10,
    width_shift_range=0.1,
    height_shift_range=0.1,
    zoom_range=0.1,
    horizontal_flip=True
)
test_datagen = ImageDataGenerator(rescale=1.0/255)

train_gen = train_datagen.flow_from_directory(
    os.path.join(BASE_DIR, "train"),
    target_size=img_size,
    color_mode="grayscale",
    class_mode="categorical",
    batch_size=batch_size,
    subset="training"
)

val_gen = train_datagen.flow_from_directory(
    os.path.join(BASE_DIR, "train"),
    target_size=img_size,
    color_mode="grayscale",
    class_mode="categorical",
    batch_size=batch_size,
    subset="validation"
)

test_gen = test_datagen.flow_from_directory(
    os.path.join(BASE_DIR, "test"),
    target_size=img_size,
    color_mode="grayscale",
    class_mode="categorical",
    batch_size=batch_size,
    shuffle=False
)

# ======================
# Stronger CNN Model
# ======================
model = Sequential([
    Conv2D(32, (3,3), activation='relu', input_shape=(48,48,1)),
    BatchNormalization(),
    MaxPooling2D(2,2),
    Dropout(0.25),

    Conv2D(64, (3,3), activation='relu'),
    BatchNormalization(),
    MaxPooling2D(2,2),
    Dropout(0.25),

    Conv2D(128, (3,3), activation='relu'),
    BatchNormalization(),
    MaxPooling2D(2,2),
    Dropout(0.25),

    Flatten(),
    Dense(256, activation='relu'),
    BatchNormalization(),
    Dropout(0.5),

    Dense(num_classes, activation='softmax')
])

model.compile(optimizer=Adam(learning_rate=0.001),
              loss="categorical_crossentropy",
              metrics=["accuracy"])

model.summary()

# ======================
# Callbacks
# ======================
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
checkpoint_path = os.path.join(MODEL_DIR, f"emotion_model_{timestamp}.keras")

callbacks = [
    EarlyStopping(monitor="val_loss", patience=7, restore_best_weights=True),
    ModelCheckpoint(checkpoint_path, save_best_only=True, monitor="val_accuracy", mode="max"),
    ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3, verbose=1)
]

# ======================
# Training
# ======================
history = model.fit(
    train_gen,
    epochs=epochs,
    validation_data=val_gen,
    callbacks=callbacks
)

# ======================
# Evaluation
# ======================
test_loss, test_acc = model.evaluate(test_gen)
print(f"✅ Test Accuracy: {test_acc * 100:.2f}%")

# Save final model
final_model_path = os.path.join(MODEL_DIR, "emotion_model.keras")
model.save(final_model_path)
print(f"✅ Model saved as {final_model_path}")

# ======================
# Confusion Matrix & Report
# ======================
y_true = test_gen.classes
y_pred_probs = model.predict(test_gen)
y_pred = np.argmax(y_pred_probs, axis=1)

cm = confusion_matrix(y_true, y_pred)
plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=list(train_gen.class_indices.keys()),
            yticklabels=list(train_gen.class_indices.keys()))
plt.title("Confusion Matrix")
plt.xlabel("Predicted")
plt.ylabel("True")
plt.savefig(os.path.join(LOGS_DIR, f"confusion_matrix_{timestamp}.png"))
plt.close()

print("Classification Report:")
print(classification_report(y_true, y_pred, target_names=list(train_gen.class_indices.keys())))

# ======================
# Training Curves
# ======================
plt.figure(figsize=(10, 5))
plt.plot(history.history['accuracy'], label="Train Accuracy")
plt.plot(history.history['val_accuracy'], label="Val Accuracy")
plt.legend()
plt.title("Accuracy Over Epochs")
plt.savefig(os.path.join(LOGS_DIR, f"accuracy_curve_{timestamp}.png"))
plt.close()

plt.figure(figsize=(10, 5))
plt.plot(history.history['loss'], label="Train Loss")
plt.plot(history.history['val_loss'], label="Val Loss")
plt.legend()
plt.title("Loss Over Epochs")
plt.savefig(os.path.join(LOGS_DIR, f"loss_curve_{timestamp}.png"))
plt.close()

# ======================
# Run Summary Logging
# ======================
summary_file = os.path.join(LOGS_DIR, "run_summary.csv")

summary_data = {
    "timestamp": timestamp,
    "epochs": len(history.history['loss']), # Log actual epochs run
    "batch_size": batch_size,
    "optimizer": "adam",
    "loss_fn": "categorical_crossentropy",
    "final_train_acc": round(history.history['accuracy'][-1], 4),
    "final_val_acc": round(history.history['val_accuracy'][-1], 4),
    "final_train_loss": round(history.history['loss'][-1], 4),
    "final_val_loss": round(history.history['val_loss'][-1], 4),
    "test_acc": round(test_acc, 4),
    "test_loss": round(test_loss, 4),
    "best_val_acc": round(max(history.history['val_accuracy']), 4)
}

file_exists = os.path.isfile(summary_file)
with open(summary_file, mode="a", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=summary_data.keys())
    if not file_exists:
        writer.writeheader()
    writer.writerow(summary_data)

print(f"✅ Run summary logged in {summary_file}")