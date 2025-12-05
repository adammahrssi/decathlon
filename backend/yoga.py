import cv2
import mediapipe as mp
import time
import math

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose


def calculate_angle(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    ang = math.degrees(math.atan2(cy - by, cx - bx) - math.atan2(ay - by, ax - bx))
    ang = abs(ang)
    if ang > 180:
        ang = 360 - ang
    return ang


REQUIRED_LMS = [
    mp_pose.PoseLandmark.LEFT_SHOULDER,
    mp_pose.PoseLandmark.RIGHT_SHOULDER,
    mp_pose.PoseLandmark.LEFT_ELBOW,
    mp_pose.PoseLandmark.RIGHT_ELBOW,
    mp_pose.PoseLandmark.LEFT_WRIST,
    mp_pose.PoseLandmark.RIGHT_WRIST,
    mp_pose.PoseLandmark.LEFT_HIP,
    mp_pose.PoseLandmark.RIGHT_HIP,
    mp_pose.PoseLandmark.LEFT_ANKLE,
    mp_pose.PoseLandmark.RIGHT_ANKLE,
]


def all_landmarks_visible(lm, min_vis=0.4):
    return all(lm[idx.value].visibility > min_vis for idx in REQUIRED_LMS)


def get_landmark(lm, landmark):
    return lm[landmark.value]


def get_angle_at_joint(lm, joint1, joint2, joint3):
    p1 = get_landmark(lm, joint1)
    p2 = get_landmark(lm, joint2)
    p3 = get_landmark(lm, joint3)
    return calculate_angle((p1.x, p1.y), (p2.x, p2.y), (p3.x, p3.y))


# ==================== YOGA POSE DETECTION ====================

def detect_mountain_pose(lm):
    """Mountain Pose: Stand straight, feet together, arms at sides"""
    l_sh = get_landmark(lm, mp_pose.PoseLandmark.LEFT_SHOULDER)
    r_sh = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_SHOULDER)
    l_hip = get_landmark(lm, mp_pose.PoseLandmark.LEFT_HIP)
    r_hip = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_HIP)
    l_ankle = get_landmark(lm, mp_pose.PoseLandmark.LEFT_ANKLE)
    r_ankle = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_ANKLE)
    l_wrist = get_landmark(lm, mp_pose.PoseLandmark.LEFT_WRIST)
    r_wrist = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_WRIST)

    shoulder_width = abs(l_sh.x - r_sh.x)

    # Feet close together
    feet_together = abs(l_ankle.x - r_ankle.x) < shoulder_width * 0.8
    # Arms down
    arms_down = l_wrist.y > l_hip.y and r_wrist.y > r_hip.y

    score = sum([feet_together, arms_down])

    feedback = []
    if not feet_together:
        feedback.append("Bring feet closer together")
    if not arms_down:
        feedback.append("Arms down at your sides")

    return score == 2, feedback


def detect_tpose(lm):
    """T-Pose: Arms extended horizontally to sides"""
    l_wrist = get_landmark(lm, mp_pose.PoseLandmark.LEFT_WRIST)
    r_wrist = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_WRIST)
    l_sh = get_landmark(lm, mp_pose.PoseLandmark.LEFT_SHOULDER)
    r_sh = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_SHOULDER)

    # Arms at shoulder level (with tolerance)
    left_level = abs(l_wrist.y - l_sh.y) < 0.12
    right_level = abs(r_wrist.y - r_sh.y) < 0.12

    # Arms extended outward
    left_extended = abs(l_wrist.x - l_sh.x) > 0.15
    right_extended = abs(r_wrist.x - r_sh.x) > 0.15

    score = sum([left_level, right_level, left_extended, right_extended])

    feedback = []
    if not (left_level and right_level):
        feedback.append("Arms at shoulder height")
    if not (left_extended and right_extended):
        feedback.append("Extend arms outward")

    return score == 4, feedback


# Two easy poses
YOGA_POSES = {
    "MOUNTAIN": {"name": "Mountain Pose", "detect": detect_mountain_pose, "hold_time": 5},
    "TPOSE": {"name": "T-Pose", "detect": detect_tpose, "hold_time": 5},
}

POSE_ORDER = ["MOUNTAIN", "TPOSE"]


# ------------------- Main -------------------
cap = cv2.VideoCapture(0)

STATE_BODY_CHECK = 0
STATE_POSE_INSTRUCTION = 1
STATE_POSE_HOLD = 2
STATE_POSE_COMPLETE = 3

with mp_pose.Pose(min_detection_confidence=0.5,
                  min_tracking_confidence=0.5) as pose:

    got_full_pose = False
    ready_to_start = False
    full_pose_time = 0

    current_state = STATE_BODY_CHECK
    current_pose_idx = 0
    pose_hold_start = 0
    instruction_start = 0
    complete_time = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(img)
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

        feedback = ""
        pose_name = ""
        hold_time_display = ""

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark

            mp_drawing.draw_landmarks(img, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

            if not all_landmarks_visible(lm):
                got_full_pose = False
                ready_to_start = False
                full_pose_time = 0
                current_state = STATE_BODY_CHECK
                feedback = "Please make your FULL BODY visible"
            else:
                if not got_full_pose:
                    got_full_pose = True
                    full_pose_time = time.time()

                elapsed = time.time() - full_pose_time
                if elapsed < 2.0:
                    feedback = f"Good! Hold still... ({2.0 - elapsed:.1f}s)"
                else:
                    ready_to_start = True

            # State machine
            if ready_to_start and current_pose_idx < len(POSE_ORDER):
                current_pose_key = POSE_ORDER[current_pose_idx]
                current_pose = YOGA_POSES[current_pose_key]
                pose_name = current_pose["name"]

                if current_state == STATE_BODY_CHECK:
                    current_state = STATE_POSE_INSTRUCTION
                    instruction_start = time.time()

                elif current_state == STATE_POSE_INSTRUCTION:
                    elapsed_inst = time.time() - instruction_start
                    if elapsed_inst < 3.0:
                        feedback = f"Next: {pose_name} - Get ready!"
                    else:
                        current_state = STATE_POSE_HOLD
                        pose_hold_start = 0

                elif current_state == STATE_POSE_HOLD:
                    is_correct, pose_feedback = current_pose["detect"](lm)

                    if is_correct:
                        if pose_hold_start == 0:
                            pose_hold_start = time.time()

                        elapsed_hold = time.time() - pose_hold_start
                        remaining = current_pose["hold_time"] - elapsed_hold

                        if remaining > 0:
                            feedback = f"PERFECT! Hold for {remaining:.1f}s"
                            hold_time_display = f"{int(remaining)}s"
                        else:
                            current_state = STATE_POSE_COMPLETE
                            complete_time = time.time()
                    else:
                        pose_hold_start = 0
                        if pose_feedback:
                            feedback = " | ".join(pose_feedback)

                elif current_state == STATE_POSE_COMPLETE:
                    feedback = f"{pose_name} COMPLETE! Great job!"
                    if time.time() - complete_time > 2.0:
                        current_pose_idx += 1
                        current_state = STATE_BODY_CHECK
                        pose_hold_start = 0

            elif current_pose_idx >= len(POSE_ORDER):
                feedback = "ALL POSES COMPLETE! Well done!"
                pose_name = "Session Complete"

        else:
            got_full_pose = False
            ready_to_start = False
            full_pose_time = 0
            current_state = STATE_BODY_CHECK
            feedback = "No pose detected"

        # Display pose name
        if pose_name:
            cv2.putText(img, pose_name, (30, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 128, 0), 2)

        # Display feedback
        cv2.putText(img, feedback, (30, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        # Display progress
        progress = f"Pose {min(current_pose_idx + 1, len(POSE_ORDER))}/{len(POSE_ORDER)}"
        cv2.putText(img, progress, (30, 120),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Display hold timer
        if hold_time_display:
            cv2.putText(img, hold_time_display, (img.shape[1] - 100, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)

        cv2.imshow("Yoga Coach", img)
        if cv2.waitKey(1) & 0xFF == 27:
            break

cap.release()
cv2.destroyAllWindows()
