"""
train_emotion_model.py — Synthetic training for facial emotion classifier.
"""
import os
import numpy as np
import tensorflow as tf
from keras import layers, models, callbacks
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# TODO: Replace synthetic data with real labelled FaceMesh data (e.g. AffectNet landmarks) for production accuracy

EMOTION_LABELS = ["calm", "neutral", "distress", "fear", "pain"]
SAMPLES_PER_CLASS = 500

def generate_synthetic_data():
    X = []
    y = []
    
    # Primary feature ranges
    # eye_open, brow_raise, mouth_open, mouth_width, eye_asym, brow_asym
    ranges = {
        "calm":     [(0.25,0.35), (0.05,0.10), (0.01,0.05), (0.30,0.38), (0,0.02), (0,0.02)],
        "neutral":  [(0.28,0.38), (0.05,0.12), (0.01,0.06), (0.28,0.36), (0,0.03), (0,0.03)],
        "distress": [(0.35,0.50), (0.15,0.25), (0.05,0.15), (0.25,0.33), (0.02,0.08), (0.03,0.10)],
        "fear":     [(0.45,0.60), (0.20,0.30), (0.08,0.20), (0.22,0.30), (0.03,0.10), (0.05,0.12)],
        "pain":     [(0.10,0.25), (0.18,0.28), (0.03,0.12), (0.20,0.28), (0.04,0.12), (0.06,0.14)]
    }

    for idx, label in enumerate(EMOTION_LABELS):
        class_ranges = ranges[label]
        for _ in range(SAMPLES_PER_CLASS):
            # 8 primary features (split eye/brow left-right)
            eye_l = np.random.uniform(*class_ranges[0])
            eye_asym_val = np.random.uniform(*class_ranges[4])
            eye_r = eye_l + eye_asym_val * np.random.choice([-1, 1])
            
            brow_l = np.random.uniform(*class_ranges[1])
            brow_asym_val = np.random.uniform(*class_ranges[5])
            brow_r = brow_l + brow_asym_val * np.random.choice([-1, 1])
            
            mouth_o = np.random.uniform(*class_ranges[2])
            mouth_w = np.random.uniform(*class_ranges[3])
            
            # Recalculate asymmetries to match feature extraction logic
            eye_asymmetry_feat = abs(eye_l - eye_r)
            brow_asymmetry_feat = abs(brow_l - brow_r)
            
            prim = [eye_l, eye_r, brow_l, brow_r, mouth_o, mouth_w, eye_asymmetry_feat, brow_asymmetry_feat]
            
            # 91 pairwise distances sampled from distributions based on primary features
            base_geography = np.random.normal(0.5, 0.15, 91)
            # Add some emotion-specific variance to pairwise distances
            emotion_variance = np.sum(prim) * 0.05
            p_dists = base_geography + np.random.normal(0, 0.01 + emotion_variance, 91)
            
            vec = np.concatenate([prim, p_dists]).astype(np.float32)
            X.append(vec)
            y.append(idx)
            
    return np.array(X), np.array(y)

def train():
    X, y = generate_synthetic_data()
    y_cat = tf.keras.utils.to_categorical(y, num_classes=5)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y_cat, test_size=0.2, random_state=42)
    
    model = models.Sequential([
        layers.Input(shape=(99,)),
        layers.Dense(128, activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(64, activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(32, activation='relu'),
        layers.Dense(5, activation='softmax')
    ])
    
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    
    os.makedirs("models", exist_ok=True)
    
    stop = callbacks.EarlyStopping(patience=10, restore_best_weights=True)
    
    print("[Trainer] Starting training on 2500 synthetic samples...")
    model.fit(X_train, y_train, epochs=80, batch_size=32, 
              validation_split=0.2, callbacks=[stop], verbose=1)
    
    loss, acc = model.evaluate(X_test, y_test, verbose=0)
    print(f"[Trainer] Final Test Accuracy: {acc*100:.2f}%")
    
    y_pred = np.argmax(model.predict(X_test, verbose=0), axis=1)
    y_true = np.argmax(y_test, axis=1)
    print("\n" + classification_report(y_true, y_pred, target_names=EMOTION_LABELS))
    
    model.save("models/emotion_model.keras")
    print("[Trainer] Model saved to models/emotion_model.keras")

if __name__ == "__main__":
    train()
