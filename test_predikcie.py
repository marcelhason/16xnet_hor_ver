import tensorflow as tf
import numpy as np
import json

model = tf.keras.models.load_model('model.keras')

with open('data.json', encoding='utf-8') as f:
    data = json.load(f)

for d in data:
    p = model.predict(np.array([d['vzor']]), verbose=0)[0][0] * 100
    nazov = d.get('nazov', '???')
    label = d['label']
    print(f"{nazov:22s}  label={label}  -> {p:.1f}%")
