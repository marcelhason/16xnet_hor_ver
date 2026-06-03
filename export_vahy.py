import tensorflow as tf
import json

model = tf.keras.models.load_model('model.keras')

vrstvy = []
for layer in model.layers:
    if len(layer.get_weights()) > 0:
        w, b = layer.get_weights()
        vrstvy.append({"weights": w.tolist(), "biases": b.tolist()})

with open('vahy.json', 'w', encoding='utf-8') as f:
    json.dump(vrstvy, f, indent=2)

print("Vahy ulozene do vahy.json")
