from flask import Flask, request, jsonify, render_template
import tensorflow as tf
import numpy as np
import json
import os
import re

app = Flask(__name__)

JSON_FILE = 'data.json'
MODEL_FILE = 'model.keras'

model = None

def nacitaj_model():
    global model
    if os.path.exists(MODEL_FILE):
        model = tf.keras.models.load_model(MODEL_FILE)
    else:
        model = tf.keras.Sequential([
            tf.keras.layers.Dense(8, activation='relu', input_shape=(16,)),
            tf.keras.layers.Dense(8, activation='relu'),
            tf.keras.layers.Dense(1, activation='sigmoid')
        ])
        model.compile(optimizer='adam', loss='mse')
    return model

def uloz_do_json(novy_vzor, label):
    data = []
    if os.path.exists(JSON_FILE):
        with open(JSON_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)

    data.append({"vzor": novy_vzor, "label": label})

    json_string = json.dumps(data, indent=2, ensure_ascii=False)
    upratany_string = re.sub(
        r'\[\s+((?:[0-9\.]+(?:,\s+)?)+)\s+\]',
        lambda m: "[" + m.group(1).replace('\n', '').replace(' ', '') + "]",
        json_string
    )

    with open(JSON_FILE, 'w', encoding='utf-8') as f:
        f.write(upratany_string)

    return data

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/vyhodnot', methods=['POST'])
def vyhodnot():
    data = request.get_json()
    pixely = data.get('pixely', [0] * 16)

    vstup = np.array([pixely])
    predikcia = model.predict(vstup, verbose=0)[0][0]
    p = float(predikcia) * 100

    if p > 65:
        vysledok = f"VERTIKALNA ({p:.1f} %)"
        typ = "vertikalna"
    elif p < 35:
        vysledok = f"HORIZONTALNA ({(100 - p):.1f} %)"
        typ = "horizontalna"
    else:
        vysledok = f"NEISTE ({p:.1f} % ver / {(100-p):.1f} % hor)"
        typ = "neiste"

    return jsonify({"vysledok": vysledok, "typ": typ, "percento": round(p, 1)})

@app.route('/trenuj', methods=['POST'])
def trenuj():
    global model
    data = request.get_json()
    pixely = data.get('pixely', [0] * 16)
    label = data.get('label', 0)

    vsetky_data = uloz_do_json(pixely, label)

    X = np.array([d['vzor'] for d in vsetky_data])
    Y = np.array([d['label'] for d in vsetky_data])

    model.fit(X, Y, epochs=100, verbose=0)
    model.save(MODEL_FILE)

    vstup = np.array([pixely])
    predikcia = model.predict(vstup, verbose=0)[0][0]
    p = float(predikcia) * 100

    if p > 65:
        vysledok = f"VERTIKALNA ({p:.1f} %)"
        typ = "vertikalna"
    elif p < 35:
        vysledok = f"HORIZONTALNA ({(100 - p):.1f} %)"
        typ = "horizontalna"
    else:
        vysledok = f"NEISTE ({p:.1f} % ver / {(100-p):.1f} % hor)"
        typ = "neiste"

    return jsonify({
        "status": "ok",
        "pocet_vzorov": int(len(vsetky_data)),
        "vysledok": vysledok,
        "typ": typ
    })

if __name__ == '__main__':
    nacitaj_model()
    app.run(debug=True, host='0.0.0.0', port=5000)
