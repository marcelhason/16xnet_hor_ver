import tensorflow as tf
import numpy as np
import json

with open('data.json', 'r') as f:
    data = json.load(f)

X_train = np.array([item['vzor'] for item in data])
Y_train = np.array([item['label'] for item in data])

print(f"Načítaných {len(X_train)} vzorov.")

model = tf.keras.Sequential([
    tf.keras.layers.Dense(8, activation='relu', input_shape=(16,)),
    tf.keras.layers.Dense(8, activation='relu'),
    tf.keras.layers.Dense(1, activation='sigmoid')
])

model.compile(optimizer='adam', loss='mse')

print("Štartujem tréning...")
model.fit(X_train, Y_train, epochs=500, verbose=0)
print("Tréning dokončený.\n")

loss = model.evaluate(X_train, Y_train, verbose=0)
print(f"MSE loss: {loss:.4f}")

model.save('model.keras')
print("Model uložený: model.keras")
