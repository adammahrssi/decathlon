from flask import Flask, jsonify
import subprocess
import sys
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np,cv2,base64
import cv2
from squat_session import SquatSession
from jumpjacks_session_simple import JumpJacksSessionSimple
from yoga_session import YogaSessionSimple






app = Flask(__name__)
CORS(app)
squat_session = SquatSession()
jump_session = JumpJacksSessionSimple()
yoga_session = YogaSessionSimple()



# Map exercise ids from the frontend to python scripts
EXERCISE_SCRIPTS = {
    "squat": "squat.py",
    "yoga": "yoga.py",
    "jumpjacks": "jumpjacks.py",
}


@app.route("/api/analyze/frame", methods=["POST"])
def analyze_frame():
    if "frame" not in request.files:
        return jsonify({"success": False, "error": "no frame"}), 400

    file = request.files["frame"]
    data = file.read()

    # Convert bytes -> numpy image
    nparr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        return jsonify({"success": False, "error": "decode failed"}), 400

    # TODO: here you can run mediapipe / your squat logic on `img`
    h, w, _ = img.shape
    print("Received frame:", w, "x", h)

    # For now, just return a dummy feedback
    return jsonify({
        "success": True,
        "message": "frame received",
        "width": int(w),
        "height": int(h),
    })

@app.route("/api/analyze/jumpjacks_simple", methods=["POST"])
def analyze_jumpjacks_simple():
    if "frame" not in request.files:
        return jsonify({"success": False, "error": "no frame"}), 400

    data = request.files["frame"].read()
    nparr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        return jsonify({"success": False, "error": "decode failed"}), 400

    annotated, info = jump_session.process_frame(img)

    _, buf = cv2.imencode(".jpg", annotated)
    jpg_b64 = base64.b64encode(buf).decode("ascii")

    info["success"] = True
    info["image"] = jpg_b64
    return jsonify(info)

@app.route("/api/start-exercise/<exercise_id>", methods=["GET"])
def start_exercise(exercise_id):
    script = EXERCISE_SCRIPTS.get(exercise_id)
    if script is None:
        return jsonify({"success": False, "message": "Unknown exercise id"}), 400

    # Optional: make sure the script file exists
    script_path = os.path.join(os.path.dirname(__file__), script)
    if not os.path.exists(script_path):
        return jsonify({"success": False, "message": "Script not found on server"}), 500

    try:
        # Start the exercise script as a separate process
        # Use sys.executable to use the same Python environment as Flask
        subprocess.Popen([sys.executable, script_path])

        # Return immediately; the OpenCV window will open on the server machine
        return jsonify({
            "success": True,
            "message": f"{exercise_id} exercise started"
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/analyze/squat_frame", methods=["POST"])
def analyze_squat_frame():
    if "frame" not in request.files:
        return jsonify({"success": False, "error": "no frame"}), 400

    data = request.files["frame"].read()
    nparr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        return jsonify({"success": False, "error": "decode failed"}), 400

    annotated, info = squat_session.process_frame(img)

    _, buf = cv2.imencode(".jpg", annotated)
    jpg_b64 = base64.b64encode(buf).decode("ascii")

    info["success"] = True
    info["image"] = jpg_b64
    return jsonify(info)

@app.route("/api/analyze/yoga_simple", methods=["POST"])
def analyze_yoga_simple():
    if "frame" not in request.files:
        return jsonify({"success": False, "error": "no frame"}), 400

    data = request.files["frame"].read()
    nparr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        return jsonify({"success": False, "error": "decode failed"}), 400

    annotated, info = yoga_session.process_frame(img)

    _, buf = cv2.imencode(".jpg", annotated)
    jpg_b64 = base64.b64encode(buf).decode("ascii")

    info["success"] = True
    info["image"] = jpg_b64
    return jsonify(info)


if __name__ == "__main__":
    # Example: run on localhost:5000
    app.run(host="0.0.0.0", port=5000, debug=True)
