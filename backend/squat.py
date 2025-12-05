import cv2
import mediapipe as mp
import time
import math

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose


# Angle calculation
def calculate_angle(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    ang = math.degrees(math.atan2(cy - by, cx - bx) - math.atan2(ay - by, ax - bx))
    ang = abs(ang)
    if ang > 180:
        ang = 360 - ang
    return ang


# Required landmarks for FRONTAL posture (both sides)
REQUIRED_LMS_FRONTAL = [
    mp_pose.PoseLandmark.LEFT_SHOULDER,
    mp_pose.PoseLandmark.RIGHT_SHOULDER,
    mp_pose.PoseLandmark.LEFT_HIP,
    mp_pose.PoseLandmark.RIGHT_HIP,
    mp_pose.PoseLandmark.LEFT_KNEE,
    mp_pose.PoseLandmark.RIGHT_KNEE,
    mp_pose.PoseLandmark.LEFT_ANKLE,
    mp_pose.PoseLandmark.RIGHT_ANKLE,
]

# Required landmarks for SIDEWAYS (only one side needed)
REQUIRED_LMS_LEFT = [
    mp_pose.PoseLandmark.LEFT_SHOULDER,
    mp_pose.PoseLandmark.LEFT_HIP,
    mp_pose.PoseLandmark.LEFT_KNEE,
    mp_pose.PoseLandmark.LEFT_ANKLE,
]

REQUIRED_LMS_RIGHT = [
    mp_pose.PoseLandmark.RIGHT_SHOULDER,
    mp_pose.PoseLandmark.RIGHT_HIP,
    mp_pose.PoseLandmark.RIGHT_KNEE,
    mp_pose.PoseLandmark.RIGHT_ANKLE,
]


def all_landmarks_visible(lm, min_vis=0.4):
    """Check if ALL landmarks (both sides) are visible - for frontal view"""
    return all(lm[idx.value].visibility > min_vis for idx in REQUIRED_LMS_FRONTAL)


def one_side_visible(lm, min_vis=0.4):
    """Check if at least ONE side is visible - for sideways view"""
    left_visible = all(lm[idx.value].visibility > min_vis for idx in REQUIRED_LMS_LEFT)
    right_visible = all(lm[idx.value].visibility > min_vis for idx in REQUIRED_LMS_RIGHT)
    
    if left_visible:
        return True, "left"
    elif right_visible:
        return True, "right"
    else:
        return False, None


def is_sideways(lm, threshold=0.08):
    l_sh = lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
    r_sh = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
    shoulder_width = abs(l_sh.x - r_sh.x)
    return shoulder_width < threshold


def get_knee_angle(lm, side="left"):
    if side == "left":
        hip = lm[mp_pose.PoseLandmark.LEFT_HIP.value]
        knee = lm[mp_pose.PoseLandmark.LEFT_KNEE.value]
        ankle = lm[mp_pose.PoseLandmark.LEFT_ANKLE.value]
    else:
        hip = lm[mp_pose.PoseLandmark.RIGHT_HIP.value]
        knee = lm[mp_pose.PoseLandmark.RIGHT_KNEE.value]
        ankle = lm[mp_pose.PoseLandmark.RIGHT_ANKLE.value]

    angle = calculate_angle(
        (hip.x, hip.y),
        (knee.x, knee.y),
        (ankle.x, ankle.y)
    )
    return angle


# ------------------- Main -------------------
cap = cv2.VideoCapture(0)

# State machine
STATE_FRONTAL_CHECK = 0
STATE_FEET_GOOD = 1
STATE_TURN_SIDEWAYS = 2
STATE_SQUAT_MODE = 3

with mp_pose.Pose(min_detection_confidence=0.5,
                  min_tracking_confidence=0.5) as pose:

    got_full_pose = False
    ready_to_correct = False
    full_pose_time = 0

    current_state = STATE_FRONTAL_CHECK
    feet_good_time = 0
    sideways_start_time = 0

    # Squat tracking
    squat_count = 0
    squat_down = False
    visible_side = "left"  # Track which side is visible when sideways

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(img)
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

        feedback = ""
        knee_angle_display = ""

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark

            # Draw landmarks
            mp_drawing.draw_landmarks(img, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

            # Different visibility checks based on state
            if current_state in [STATE_FRONTAL_CHECK, STATE_FEET_GOOD]:
                # FRONTAL states: need both sides visible
                if not all_landmarks_visible(lm):
                    got_full_pose = False
                    ready_to_correct = False
                    full_pose_time = 0
                    current_state = STATE_FRONTAL_CHECK
                    feet_good_time = 0
                    feedback = "Please make your FULL BODY visible"
                else:
                    if not got_full_pose:
                        got_full_pose = True
                        full_pose_time = time.time()

                    elapsed = time.time() - full_pose_time
                    if elapsed < 2.0:
                        feedback = "Good! Hold still..."
                    else:
                        ready_to_correct = True

            else:
                # SIDEWAYS states: only need one side visible
                side_ok, detected_side = one_side_visible(lm)
                if not side_ok:
                    feedback = "Make sure one SIDE of your body is visible"
                else:
                    ready_to_correct = True
                    visible_side = detected_side

            # Posture correction state machine
            if ready_to_correct:

                # === STATE: FRONTAL CHECK ===
                if current_state == STATE_FRONTAL_CHECK:
                    l_sh = lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
                    r_sh = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
                    l_an = lm[mp_pose.PoseLandmark.LEFT_ANKLE.value]
                    r_an = lm[mp_pose.PoseLandmark.RIGHT_ANKLE.value]

                    shoulder_width = abs(l_sh.x - r_sh.x)
                    feet_width = abs(l_an.x - r_an.x)

                    if feet_width < shoulder_width * 1.05:
                        feedback = f"Spread your feet WIDER (feet: {feet_width:.2f} < shoulders: {shoulder_width:.2f})"
                        feet_good_time = 0
                    else:
                        current_state = STATE_FEET_GOOD
                        feet_good_time = time.time()

                # === STATE: FEET GOOD ===
                elif current_state == STATE_FEET_GOOD:
                    l_sh = lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
                    r_sh = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
                    l_an = lm[mp_pose.PoseLandmark.LEFT_ANKLE.value]
                    r_an = lm[mp_pose.PoseLandmark.RIGHT_ANKLE.value]

                    shoulder_width = abs(l_sh.x - r_sh.x)
                    feet_width = abs(l_an.x - r_an.x)

                    if feet_width < shoulder_width * 1.05:
                        current_state = STATE_FRONTAL_CHECK
                        feet_good_time = 0
                        feedback = "Spread your feet WIDER again"
                    else:
                        elapsed_feet = time.time() - feet_good_time
                        if elapsed_feet < 2.0:
                            feedback = f"FEET POSTURE GOOD! Hold... ({2.0 - elapsed_feet:.1f}s)"
                        else:
                            current_state = STATE_TURN_SIDEWAYS
                            sideways_start_time = 0
                            feedback = "Now TURN SIDEWAYS"

                # === STATE: TURN SIDEWAYS ===
                elif current_state == STATE_TURN_SIDEWAYS:
                    if is_sideways(lm):
                        if sideways_start_time == 0:
                            sideways_start_time = time.time()
                        elapsed_sideways = time.time() - sideways_start_time
                        if elapsed_sideways < 1.5:
                            feedback = f"Good! Hold sideways... ({1.5 - elapsed_sideways:.1f}s)"
                        else:
                            current_state = STATE_SQUAT_MODE
                            squat_count = 0
                            squat_down = False
                            feedback = "Ready! Start your SQUATS"
                    else:
                        sideways_start_time = 0
                        feedback = "Please turn SIDEWAYS to the camera"

                # === STATE: SQUAT MODE ===
                elif current_state == STATE_SQUAT_MODE:
                    if not is_sideways(lm):
                        feedback = "Turn sideways again to continue"
                    else:
                        # Use the visible side for knee angle
                        knee_angle = get_knee_angle(lm, visible_side)
                        knee_angle_display = f"Knee Angle: {int(knee_angle)} deg ({visible_side} side)"

                        # Squat counting logic
                        if knee_angle <= 90:
                            if not squat_down:
                                squat_down = True
                                feedback = "GOOD DEPTH! Now stand up"
                            else:
                                feedback = "Hold... now stand up!"
                        else:
                            if squat_down and knee_angle > 160:
                                squat_count += 1
                                squat_down = False
                                feedback = f"REP COUNTED! Total: {squat_count}"
                            elif squat_down:
                                feedback = "Stand up fully to count rep"
                            else:
                                if knee_angle > 160:
                                    feedback = f"Squat down (knee to 90 deg) | Reps: {squat_count}"
                                else:
                                    feedback = f"Go lower! Need 90 deg | Reps: {squat_count}"

        else:
            got_full_pose = False
            ready_to_correct = False
            full_pose_time = 0
            current_state = STATE_FRONTAL_CHECK
            feet_good_time = 0
            feedback = "No pose detected"

        # Display feedback
        cv2.putText(img, feedback, (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        # Display knee angle when in squat mode
        if knee_angle_display:
            cv2.putText(img, knee_angle_display, (30, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

        # Display current state
        state_names = ["FRONTAL CHECK", "FEET GOOD", "TURN SIDEWAYS", "SQUAT MODE"]
        cv2.putText(img, f"State: {state_names[current_state]}", (30, 130),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Display squat count in squat mode
        if current_state == STATE_SQUAT_MODE:
            cv2.putText(img, f"Squats: {squat_count}", (30, 170),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)

        cv2.imshow("Posture & Squat Counter", img)
        if cv2.waitKey(1) & 0xFF == 27:
            break

cap.release()
cv2.destroyAllWindows()

