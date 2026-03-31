function startCamera() {

navigator.mediaDevices.getUserMedia({ video: true })

.then(function(stream) {

document.getElementById("video").srcObject = stream;

})

.catch(function(error) {

alert("Camera access denied!");

});

}



function captureFrame() {

let loader =
document.getElementById("loader");

loader.style.display = "block";

let video =
document.getElementById("video");

let canvas =
document.createElement("canvas");

canvas.width = 224;
canvas.height = 224;

let context =
canvas.getContext("2d");

context.drawImage(
video,
0,
0,
224,
224
);

let imageData =
canvas.toDataURL("image/jpeg");


/* Show Captured Image */

let capturedImg =
document.getElementById("capturedImage");

capturedImg.src = imageData;

capturedImg.style.display = "block";

document.getElementById("captureTitle").style.display =
"block";


fetch("/predict_webcam", {

method: "POST",

headers: {

"Content-Type": "application/json"

},

body: JSON.stringify({

image: imageData

})

})

.then(response => response.json())

.then(data => {

loader.style.display = "none";


/* Not Yoga */

if (data.pose === "Not Yoga Pose") {

document.getElementById("pose").innerText =
"⚠ No Yoga Pose Detected";

document.getElementById("duration").innerText =
"Please perform a valid yoga pose.";

document.getElementById("benefits").innerText = "";

document.getElementById("confidenceBar").style.width =
"0%";

document.getElementById("confidenceText").innerText =
"";

document.getElementById("referenceImage").style.display =
"none";

document.getElementById("referenceTitle").style.display =
"none";

return;

}


/* Show Prediction */

document.getElementById("pose").innerText =
"Pose: " + data.pose;

document.getElementById("duration").innerText =
data.duration;

document.getElementById("benefits").innerText =
data.benefits;


/* Confidence */

let confidence =
data.confidence;

document.getElementById("confidenceText").innerText =
"Confidence: " + confidence + "%";

document.getElementById("confidenceBar").style.width =
confidence + "%";


/* Reference */

let refImg =
document.getElementById("referenceImage");

refImg.src =
"/static/reference_images/" +
data.reference_image;

refImg.style.display = "block";

document.getElementById("referenceTitle").style.display =
"block";

})

.catch(error => {

loader.style.display = "none";

console.error(error);

});

}