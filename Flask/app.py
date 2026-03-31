from flask import Flask, render_template, request, jsonify
import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing import image
import os
import base64
import cv2

app = Flask(__name__)

# Load trained model
model = tf.keras.models.load_model("xcep_yoga.h5")

# Class labels
classes = ['Downdog', 'Goddess', 'Plank', 'Tree', 'Warrior2']


# Pose Information (UPDATED — using pose names)

pose_info = {

"Downdog": {
"duration": "Hold for 30–60 seconds",
"benefits": "Improves flexibility, stretches hamstrings and spine.",
"reference": "Downdog.jpg"
},

"Goddess": {
"duration": "Hold for 30–45 seconds",
"benefits": "Strengthens legs, improves balance and posture.",
"reference": "Goddess.jpg"
},

"Plank": {
"duration": "Hold for 20–40 seconds",
"benefits": "Strengthens core, arms and shoulders.",
"reference": "Plank.jpg"
},

"Tree": {
"duration": "Hold for 30–60 seconds",
"benefits": "Improves balance and concentration.",
"reference": "Tree.jpg"
},

"Warrior2": {
"duration": "Hold for 30–60 seconds",
"benefits": "Strengthens legs and improves endurance.",
"reference": "Warrior2.jpg"
}

}


# ===============================
# Prediction Function
# ===============================

def predict_frame(frame):

    frame = cv2.resize(frame, (224,224))
    frame = frame / 255.0

    frame = np.expand_dims(frame, axis=0)

    prediction = model.predict(frame)

    confidence = np.max(prediction)

    predicted_class = classes[np.argmax(prediction)]

    # Confidence threshold
    if confidence < 0.70:

        predicted_class = "Not Yoga Pose"

    return predicted_class, confidence


# ===============================
# ROUTES
# ===============================

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/input')
def input_page():
    return render_template('input.html')


# Upload Prediction

@app.route('/predict', methods=['POST'])
def upload():

    if 'file' not in request.files:
        return "No file uploaded"

    f = request.files['file']

    if f.filename == '':
        return "No selected file"

    filepath = os.path.join("static", f.filename)

    f.save(filepath)

    img = image.load_img(filepath, target_size=(224,224))
    img_array = image.img_to_array(img)

    img_array = np.expand_dims(img_array, axis=0)
    img_array = img_array / 255.0

    prediction = model.predict(img_array)

    result = classes[np.argmax(prediction)]

    return render_template(
        'output.html',
        prediction=result,
        img_path=filepath
    )


# Webcam Page

@app.route('/webcam')
def webcam_page():
    return render_template('webcam.html')


# Webcam Prediction API

@app.route('/predict_webcam', methods=['POST'])
def predict_webcam():

    data = request.json['image']

    image_data = data.split(',')[1]

    image_bytes = base64.b64decode(image_data)

    np_arr = np.frombuffer(image_bytes, np.uint8)

    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    pose, confidence = predict_frame(frame)

    # If not yoga pose
    if pose == "Not Yoga Pose":

        return jsonify({

            "pose": pose,
            "duration": "",
            "benefits": "",
            "reference_image": "",
            "confidence": round(confidence * 100, 2)

        })

    info = pose_info[pose]

    return jsonify({

        "pose": pose,
        "duration": info["duration"],
        "benefits": info["benefits"],
        "reference_image": info["reference"],
        "confidence": round(confidence * 100, 2)

    })


# ===============================

if __name__ == "__main__":
    app.run(debug=True)