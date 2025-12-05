import cv2
import mediapipe as mp
import time

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose


# Required landmarks for jumping jacks (frontal view, both sides)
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


def get_feet_distance(lm):
    l_ankle = lm[mp_pose.PoseLandmark.LEFT_ANKLE.value]
    r_ankle = lm[mp_pose.PoseLandmark.RIGHT_ANKLE.value]
    return abs(l_ankle.x - r_ankle.x)


def get_shoulder_width(lm):
    l_sh = lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
    r_sh = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
    return abs(l_sh.x - r_sh.x)


def are_arms_up(lm):
    l_wrist = lm[mp_pose.PoseLandmark.LEFT_WRIST.value]
    r_wrist = lm[mp_pose.PoseLandmark.RIGHT_WRIST.value]
    l_shoulder = lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
    r_shoulder = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]

    left_up = l_wrist.y < l_shoulder.y
    right_up = r_wrist.y < r_shoulder.y

    return left_up and right_up


def are_arms_down(lm):
    l_wrist = lm[mp_pose.PoseLandmark.LEFT_WRIST.value]
    r_wrist = lm[mp_pose.PoseLandmark.RIGHT_WRIST.value]
    l_shoulder = lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
    r_shoulder = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]

    left_down = l_wrist.y > l_shoulder.y
    right_down = r_wrist.y > r_shoulder.y

    return left_down and right_down


def is_open_position(lm, shoulder_width):
    feet_apart = get_feet_distance(lm) > shoulder_width * 1.2
    arms_up = are_arms_up(lm)
    return feet_apart and arms_up


def is_closed_position(lm, shoulder_width):
    feet_together = get_feet_distance(lm) < shoulder_width * 0.5
    arms_down = are_arms_down(lm)
    return feet_together and arms_down


# ------------------- Main -------------------
cap = cv2.VideoCapture(0)

STATE_BODY_CHECK = 0
STATE_READY_POSITION = 1
STATE_JUMPING_JACK_MODE = 2

with mp_pose.Pose(min_detection_confidence=0.5,
                  min_tracking_confidence=0.5) as pose:

    got_full_pose = False
    ready_to_start = False
    full_pose_time = 0

    current_state = STATE_BODY_CHECK
    ready_position_time = 0

    jack_count = 0
    in_open_position = False

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(img)
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

        feedback = ""

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark

            mp_drawing.draw_landmarks(img, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

            if not all_landmarks_visible(lm):
                got_full_pose = False
                ready_to_start = False
                full_pose_time = 0
                current_state = STATE_BODY_CHECK
                ready_position_time = 0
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
            if ready_to_start:
                shoulder_width = get_shoulder_width(lm)

                # === STATE: BODY CHECK ===
                if current_state == STATE_BODY_CHECK:
                    current_state = STATE_READY_POSITION
                    ready_position_time = 0

                # === STATE: READY POSITION ===
                elif current_state == STATE_READY_POSITION:
                    if is_closed_position(lm, shoulder_width):
                        if ready_position_time == 0:
                            ready_position_time = time.time()

                        elapsed_ready = time.time() - ready_position_time
                        if elapsed_ready < 1.5:
                            feedback = f"Good starting position! Hold... ({1.5 - elapsed_ready:.1f}s)"
                        else:
                            current_state = STATE_JUMPING_JACK_MODE
                            jack_count = 0
                            in_open_position = False
                            feedback = "GO! Start jumping jacks!"
                    else:
                        ready_position_time = 0
                        feet_ok = get_feet_distance(lm) < shoulder_width * 0.5
                        arms_ok = are_arms_down(lm)

                        if not feet_ok and not arms_ok:
                            feedback = "Feet TOGETHER + Arms DOWN"
                        elif not feet_ok:
                            feedback = "Bring your FEET TOGETHER"
                        elif not arms_ok:
                            feedback = "Put your ARMS DOWN at your sides"

                # === STATE: JUMPING JACK MODE ===
                elif current_state == STATE_JUMPING_JACK_MODE:

                    if is_open_position(lm, shoulder_width):
                        if not in_open_position:
                            in_open_position = True
                        feedback = "OPEN! Now close!"

                    elif is_closed_position(lm, shoulder_width):
                        if in_open_position:
                            jack_count += 1
                            in_open_position = False
                        feedback = "CLOSED! Jump open!"

                    else:
                        # In transition
                        feet_ok = get_feet_distance(lm) > shoulder_width * 1.2
                        arms_ok = are_arms_up(lm)
                        
                        if in_open_position:
                            feedback = "Return to closed position"
                        else:
                            if not feet_ok and not arms_ok:
                                feedback = "Jump! Feet apart + Arms up!"
                            elif not feet_ok:
                                feedback = "Spread your FEET wider!"
                            elif not arms_ok:
                                feedback = "Raise your ARMS higher!"

        else:
            got_full_pose = False
            ready_to_start = False
            full_pose_time = 0
            current_state = STATE_BODY_CHECK
            ready_position_time = 0
            feedback = "No pose detected"

        # Display feedback
        cv2.putText(img, feedback, (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        # Display current state
        state_names = ["BODY CHECK", "READY POSITION", "JUMPING JACKS"]
        cv2.putText(img, f"State: {state_names[current_state]}", (30, 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Display count in jumping jack mode
        if current_state == STATE_JUMPING_JACK_MODE:
            cv2.putText(img, f"Count: {jack_count}", (30, 140),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)

        cv2.imshow("Jumping Jacks", img)
        if cv2.waitKey(1) & 0xFF == 27:
            break

cap.release()
cv2.destroyAllWindows()
