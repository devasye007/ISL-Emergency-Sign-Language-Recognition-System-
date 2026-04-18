import json
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from keras.callbacks import EarlyStopping, ReduceLROnPlateau
from keras.layers import LSTM, BatchNormalization, Dense, Dropout
from keras.models import Sequential
from keras.utils import to_categorical


DATASET_PATH = Path("dataset_csv")
MODELS_DIR = Path("models")
SEQUENCE_LEN = 15
FEATURES = 126
AUGMENTED_COPIES = 8
FRAME_NOISE_STD = 0.005
TIME_WARP_RANGE = (0.8, 1.2)
RNG = np.random.default_rng(42)


def load_dataset():
    frames = []
    labels = []

    for csv_file in sorted(DATASET_PATH.glob("*.csv")):
        label = csv_file.stem
        data = pd.read_csv(csv_file, header=None).values.astype(np.float32)

        for row in data:
            if row.shape[0] != FEATURES:
                raise ValueError(f"{csv_file} contains a row with {row.shape[0]} features, expected {FEATURES}")
            frames.append(row)
            labels.append(label)

    if not frames:
        raise FileNotFoundError(f"No CSV files found in {DATASET_PATH.resolve()}")

    return np.array(frames, dtype=np.float32), np.array(labels)


def flip_x_coords(frame):
    flipped = frame.copy()
    flipped[0::3] = 1.0 - flipped[0::3]
    return flipped


def augment_frame(frame):
    augmented = frame.copy()
    augmented += RNG.normal(0.0, FRAME_NOISE_STD, size=augmented.shape)
    augmented *= RNG.uniform(0.9, 1.1)

    if RNG.random() < 0.5:
        augmented = flip_x_coords(augmented)

    return np.clip(augmented, -1.5, 1.5)


def create_base_sequence(frame):
    sequence = np.repeat(frame[np.newaxis, :], SEQUENCE_LEN, axis=0)
    sequence += RNG.normal(0.0, FRAME_NOISE_STD, size=sequence.shape)
    return sequence.astype(np.float32)


def time_warp_sequence(sequence):
    warp_factor = RNG.uniform(*TIME_WARP_RANGE)
    warped_steps = max(2, int(round(SEQUENCE_LEN * warp_factor)))
    source_idx = np.linspace(0, SEQUENCE_LEN - 1, num=SEQUENCE_LEN)
    warped_idx = np.linspace(0, SEQUENCE_LEN - 1, num=warped_steps)

    warped = np.empty((warped_steps, sequence.shape[1]), dtype=np.float32)
    for feature_idx in range(sequence.shape[1]):
        warped[:, feature_idx] = np.interp(warped_idx, source_idx, sequence[:, feature_idx])

    target_idx = np.linspace(0, warped_steps - 1, num=SEQUENCE_LEN)
    restored = np.empty_like(sequence, dtype=np.float32)
    for feature_idx in range(sequence.shape[1]):
        restored[:, feature_idx] = np.interp(target_idx, np.arange(warped_steps), warped[:, feature_idx])

    return restored.astype(np.float32)


def build_sequences(frames, labels):
    sequences = []
    expanded_labels = []

    for frame, label in zip(frames, labels):
        sequences.append(create_base_sequence(frame))
        expanded_labels.append(label)

        for _ in range(AUGMENTED_COPIES):
            augmented_frame = augment_frame(frame)
            augmented_sequence = create_base_sequence(augmented_frame)
            augmented_sequence = time_warp_sequence(augmented_sequence)
            sequences.append(augmented_sequence)
            expanded_labels.append(label)

    return np.array(sequences, dtype=np.float32), np.array(expanded_labels)


def build_model(num_classes):
    model = Sequential(
        [
            LSTM(128, return_sequences=True, input_shape=(SEQUENCE_LEN, FEATURES)),
            Dropout(0.3),
            LSTM(64),
            Dropout(0.3),
            Dense(64, activation="relu"),
            BatchNormalization(),
            Dense(num_classes, activation="softmax"),
        ]
    )

    model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
    return model


def save_confusion_matrix(y_true, y_pred, labels):
    cm = confusion_matrix(y_true, y_pred, labels=np.arange(len(labels)))
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Reds", xticklabels=labels, yticklabels=labels)
    plt.title("ISL v2 Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("True")
    plt.tight_layout()
    plt.savefig(MODELS_DIR / "confusion_matrix.png", dpi=200)
    plt.close()


def main():
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    frames, labels = load_dataset()
    sequences, expanded_labels = build_sequences(frames, labels)

    encoder = LabelEncoder()
    encoded_labels = encoder.fit_transform(expanded_labels)
    categorical_labels = to_categorical(encoded_labels)

    X_train, X_test, y_train, y_test, y_train_ids, y_test_ids = train_test_split(
        sequences,
        categorical_labels,
        encoded_labels,
        test_size=0.2,
        random_state=42,
        stratify=encoded_labels,
    )

    model = build_model(num_classes=len(encoder.classes_))
    callbacks = [
        EarlyStopping(monitor="val_loss", patience=10, restore_best_weights=True),
        ReduceLROnPlateau(monitor="val_loss", patience=5, factor=0.5, min_lr=1e-5),
    ]

    print(f"Original frames: {len(frames)}")
    print(f"Training sequences after augmentation: {len(sequences)}")
    print(f"Classes: {list(encoder.classes_)}")

    model.fit(
        X_train,
        y_train,
        validation_split=0.2,
        epochs=100,
        batch_size=32,
        callbacks=callbacks,
        verbose=1,
    )

    predictions = model.predict(X_test, verbose=0)
    predicted_ids = np.argmax(predictions, axis=1)

    print("\nClassification Report:")
    print(
        classification_report(
            y_test_ids,
            predicted_ids,
            target_names=encoder.classes_,
            digits=4,
            zero_division=0,
        )
    )

    save_confusion_matrix(y_test_ids, predicted_ids, encoder.classes_)

    model.save(MODELS_DIR / "isl_lstm_model.keras")
    with open(MODELS_DIR / "labels.json", "w", encoding="utf-8") as f:
        json.dump(list(encoder.classes_), f, indent=2, ensure_ascii=False)

    print(f"Saved model to {MODELS_DIR / 'isl_lstm_model.keras'}")
    print(f"Saved labels to {MODELS_DIR / 'labels.json'}")
    print(f"Saved confusion matrix to {MODELS_DIR / 'confusion_matrix.png'}")


if __name__ == "__main__":
    main()
