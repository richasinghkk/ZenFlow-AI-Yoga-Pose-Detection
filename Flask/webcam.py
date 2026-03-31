from flask import Flask, render_template, request, jsonify
import numpy as np
import tensorflow as tf
import base64
import cv2
import os

app = Flask(__name__)

# Load model
model = tf.keras.models.load_model("xcep_yoga.h5")

classes = ['Downdog', 'Goddess', 'Plank', 'Tree', 'Warrior2']


# Pose info dictionary
pose_info = {

"Downdog": {
"duration": "Recommended Duration: Hold for 30–60 seconds",
"benefits": "Benefits: Improves flexibility, stretches hamstrings and spine.",
"reference": "downdog.jpg"
},

"Goddess": {
"duration": "Recommended Duration: Hold for 30–45 seconds",
"benefits": "Benefits: Strengthens legs and improves posture.",
"reference": "goddess.jpg"
},

"Plank": {
"duration": "Recommended Duration: Hold for 20–40 seconds",
"benefits": "Benefits: Strengthens core and arms.",
"reference": "plank.jpg"
},

"Tree": {
"duration": "Recommended Duration: Hold for 30–60 seconds",
"benefits": "Benefits: Improves balance and concentration.",
"reference": "tree.jpg"
},

"Warrior2": {
"duration": "Recommended Duration: Hold for 30–60 seconds",
"benefits": "Benefits: Builds stamina and strengthens legs.",
"reference": "warrior2.jpg"
}

}


def predict_frame(frame):

    frame = cv2.resize(frame, (224,224))
    frame = frame / 255.0

    frame = np.expand_dims(frame, axis=0)

    prediction = model.predict(frame)

    index = np.argmax(prediction)

    return classes[index]


@app.route('/')
def home():
    return render_template("index.html")


@app.route('/webcam')
def webcam():
    return render_template("webcam.html")


@app.route('/predict_webcam', methods=['POST'])
def predict_webcam():

    data = request.json['image']

    image_data = data.split(',')[1]

    image_bytes = base64.b64decode(image_data)

    np_arr = np.frombuffer(image_bytes, np.uint8)

    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    pose = predict_frame(frame)

    info = pose_info[pose]

    return jsonify({

        "pose": pose,
        "duration": info["duration"],
        "benefits": info["benefits"],
        "reference_image": info["reference"]

    })


if __name__ == "__main__":
    app.run(debug=True)