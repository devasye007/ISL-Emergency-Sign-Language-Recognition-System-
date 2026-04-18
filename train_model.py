import pandas as pd
import os
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from tensorflow.keras.utils import to_categorical

DATASET_PATH = "dataset_csv"

X = []
y = []

for file in os.listdir(DATASET_PATH):
    if file.endswith(".csv"):
        label = file.replace(".csv","")
        data = pd.read_csv(os.path.join(DATASET_PATH,file),header=None)

        for row in data.values:
            X.append(row)
            y.append(label)

X = np.array(X)
y = np.array(y)

print("Total samples:", len(X))

encoder = LabelEncoder()
y_encoded = encoder.fit_transform(y)
y_cat = to_categorical(y_encoded)

X_train,X_test,y_train,y_test = train_test_split(X,y_cat,test_size=0.2)

model = Sequential()
model.add(Dense(128, activation='relu', input_shape=(126,)))
model.add(Dense(64, activation='relu'))
model.add(Dense(len(encoder.classes_), activation='softmax'))

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

print("Training starting...")

model.fit(X_train, y_train, epochs=30)

loss,acc = model.evaluate(X_test, y_test)

print("Accuracy:", acc)

model.save("isl_model.h5")

print("Model saved")