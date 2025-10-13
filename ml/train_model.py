import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import datetime
import csv
import tensorflow as tf

from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense, GlobalAveragePooling2D, Dropout, Lambda
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
from tensorflow.keras.applications import MobileNetV2
from sklearn.metrics import classification_report, confusion_matrix, precision_score, recall_score, f1_score

# ======================
# Paths (relative to train_model.py inside ml/)
# ======================
BASE_DIR = os.path.join("data", "augmented")   # ml/data/augmented
MODEL_DIR = "."                                # current ml folder
LOGS_DIR = os.path.join("logs")                # ml/logs

# Ensure folders exist
os.makedirs(MODEL_DIR, exist_ok=True)
if not os.path.exists(LOGS_DIR):
    raise FileNotFoundError(f"{LOGS_DIR} does not exist. Please create it manually inside ml folder.")

# ======================
# Hyperparameters
# ======================
img_size = (48, 48)
batch_size = 64
epochs = 30
num_classes = 6  # Angry, Fear, Happy, Sad, Surprise, Neutral
initial_lr = 0.0005

# ======================
# Data Generators
# ======================
def preprocess_grayscale_to_rgb(x):
    return tf.image.grayscale_to_rgb(x)

train_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2,
    rotation_range=10,
    width_shift_range=0.1,
    height_shift_range=0.1,
    zoom_range=0.1,
    horizontal_flip=True
)

test_datagen = ImageDataGenerator(rescale=1./255)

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
# Build MobileNetV2 Model
# ======================
inputs = Input(shape=(48,48,1))
x = Lambda(preprocess_grayscale_to_rgb)(inputs)  # convert grayscale to 3 channels

base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(48,48,3))
x = base_model(x, training=False)
x = GlobalAveragePooling2D()(x)
x = Dropout(0.5)(x)
outputs = Dense(num_classes, activation='softmax')(x)

model = Model(inputs, outputs)
model.compile(optimizer=Adam(learning_rate=initial_lr), loss='categorical_crossentropy', metrics=['accuracy'])
model.summary()

# ======================
# Callbacks
# ======================
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
checkpoint_path = os.path.join(MODEL_DIR, f"mobilenetv2_emotion_{timestamp}.keras")

callbacks = [
    EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True),
    ModelCheckpoint(checkpoint_path, save_best_only=True, monitor='val_accuracy', mode='max'),
    ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=3, verbose=1)
]

# ======================
# Training
# ======================
history = model.fit(
    train_gen,
    validation_data=val_gen,
    epochs=epochs,
    callbacks=callbacks
)

# ======================
# Evaluation
# ======================
test_loss, test_acc = model.evaluate(test_gen)
print(f"✅ Test Accuracy: {test_acc*100:.2f}%")

final_model_path = os.path.join(MODEL_DIR, "mobilenetv2_emotion_final.keras")
model.save(final_model_path)
print(f"✅ Model saved as {final_model_path}")

# ======================
# Confusion Matrix & Classification Report
# ======================
y_true = test_gen.classes
y_pred = np.argmax(model.predict(test_gen), axis=1)

cm = confusion_matrix(y_true, y_pred)
plt.figure(figsize=(8,6))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=list(train_gen.class_indices.keys()),
            yticklabels=list(train_gen.class_indices.keys()))
plt.title("Confusion Matrix")
plt.xlabel("Predicted")
plt.ylabel("True")
plt.savefig(os.path.join(LOGS_DIR, f"confusion_matrix_{timestamp}.png"))
plt.close()

print(classification_report(y_true, y_pred, target_names=list(train_gen.class_indices.keys())))

# ======================
# Metrics Curves
# ======================
plt.figure(figsize=(10,5))
plt.plot(history.history['accuracy'], label="Train Accuracy")
plt.plot(history.history['val_accuracy'], label="Val Accuracy")
plt.legend()
plt.title("Accuracy Curve")
plt.savefig(os.path.join(LOGS_DIR, f"accuracy_curve_{timestamp}.png"))
plt.close()

plt.figure(figsize=(10,5))
plt.plot(history.history['loss'], label="Train Loss")
plt.plot(history.history['val_loss'], label="Val Loss")
plt.legend()
plt.title("Loss Curve")
plt.savefig(os.path.join(LOGS_DIR, f"loss_curve_{timestamp}.png"))
plt.close()

precision = precision_score(y_true, y_pred, average=None)
recall = recall_score(y_true, y_pred, average=None)
f1 = f1_score(y_true, y_pred, average=None)

plt.figure(figsize=(10,5))
plt.plot(precision, label="Precision per class")
plt.plot(recall, label="Recall per class")
plt.plot(f1, label="F1 per class")
plt.legend()
plt.title("Precision / Recall / F1 per Class")
plt.savefig(os.path.join(LOGS_DIR, f"prf_curve_{timestamp}.png"))
plt.close()

# ======================
# Run Summary Logging
# ======================
summary_file = os.path.join(LOGS_DIR, "run_summary.csv")
summary_data = {
    "timestamp": timestamp,
    "epochs": len(history.history['loss']),
    "batch_size": batch_size,
    "optimizer": "adam",
    "loss_fn": "categorical_crossentropy",
    "final_train_acc": round(history.history['accuracy'][-1],4),
    "final_val_acc": round(history.history['val_accuracy'][-1],4),
    "final_train_loss": round(history.history['loss'][-1],4),
    "final_val_loss": round(history.history['val_loss'][-1],4),
    "test_acc": round(test_acc,4),
    "test_loss": round(test_loss,4),
    "best_val_acc": round(max(history.history['val_accuracy']),4),
    "precision_per_class": [round(p,4) for p in precision],
    "recall_per_class": [round(r,4) for r in recall],
    "f1_per_class": [round(f,4) for f in f1]
}

file_exists = os.path.isfile(summary_file)
with open(summary_file, mode="a", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=summary_data.keys())
    if not file_exists:
        writer.writeheader()
    writer.writerow(summary_data)

print(f"✅ Run summary logged in {summary_file}")
