# squat_session.py
import cv2
import mediapipe as mp
import time
import math

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

# ---------- helpers copied from your script ----------

def calculate_angle(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    ang = math.degrees(
        math.atan2(cy - by, cx - bx) - math.atan2(ay - by, ax - bx)
    )
    ang = abs(ang)
    if ang > 180:
        ang = 360 - ang
    return ang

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
    return all(lm[idx.value].visibility > min_vis for idx in REQUIRED_LMS_FRONTAL)

def one_side_visible(lm, min_vis=0.4):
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
        (ankle.x, ankle.y),
    )
    return angle

# ---------- session class ----------

class SquatSession:
    def __init__(self):
        self.pose = mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

        # states
        self.STATE_FRONTAL_CHECK = 0
        self.STATE_FEET_GOOD = 1
        self.STATE_TURN_SIDEWAYS = 2
        self.STATE_SQUAT_MODE = 3

        self.got_full_pose = False
        self.ready_to_correct = False
        self.full_pose_time = 0.0

        self.current_state = self.STATE_FRONTAL_CHECK
        self.feet_good_time = 0.0
        self.sideways_start_time = 0.0

        self.squat_count = 0
        self.squat_down = False
        self.visible_side = "left"

    def reset(self):
        self.got_full_pose = False
        self.ready_to_correct = False
        self.full_pose_time = 0.0
        self.current_state = self.STATE_FRONTAL_CHECK
        self.feet_good_time = 0.0
        self.sideways_start_time = 0.0
        self.squat_count = 0
        self.squat_down = False
        self.visible_side = "left"

    def process_frame(self, frame_bgr):
        """
        Process a single BGR frame, update internal state, draw overlays
        directly on frame_bgr, and return feedback as dict.
        """
        img = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        results = self.pose.process(img)
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

        feedback = ""
        knee_angle_display = ""

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark

            # draw landmarks on the image
            mp_drawing.draw_landmarks(
                img, results.pose_landmarks, mp_pose.POSE_CONNECTIONS
            )

            # visibility checks
            if self.current_state in [self.STATE_FRONTAL_CHECK, self.STATE_FEET_GOOD]:
                if not all_landmarks_visible(lm):
                    self.got_full_pose = False
                    self.ready_to_correct = False
                    self.full_pose_time = 0.0
                    self.current_state = self.STATE_FRONTAL_CHECK
                    self.feet_good_time = 0.0
                    feedback = "Please make your FULL BODY visible"
                else:
                    if not self.got_full_pose:
                        self.got_full_pose = True
                        self.full_pose_time = time.time()

                    elapsed = time.time() - self.full_pose_time
                    if elapsed < 2.0:
                        feedback = "Good! Hold still..."
                    else:
                        self.ready_to_correct = True
            else:
                # sideways states: only need one side visible
                side_ok, detected_side = one_side_visible(lm)
                if not side_ok:
                    feedback = "Make sure one SIDE of your body is visible"
                else:
                    self.ready_to_correct = True
                    self.visible_side = detected_side

            # state machine
            if self.ready_to_correct:
                # FRONTAL CHECK
                if self.current_state == self.STATE_FRONTAL_CHECK:
                    l_sh = lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
                    r_sh = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
                    l_an = lm[mp_pose.PoseLandmark.LEFT_ANKLE.value]
                    r_an = lm[mp_pose.PoseLandmark.RIGHT_ANKLE.value]

                    shoulder_width = abs(l_sh.x - r_sh.x)
                    feet_width = abs(l_an.x - r_an.x)

                    if feet_width < shoulder_width * 1.05:
                        feedback = (
                            f"Spread your feet WIDER "
                            f"(feet: {feet_width:.2f} < shoulders: {shoulder_width:.2f})"
                        )
                        self.feet_good_time = 0.0
                    else:
                        self.current_state = self.STATE_FEET_GOOD
                        self.feet_good_time = time.time()

                # FEET GOOD
                elif self.current_state == self.STATE_FEET_GOOD:
                    l_sh = lm[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
                    r_sh = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
                    l_an = lm[mp_pose.PoseLandmark.LEFT_ANKLE.value]
                    r_an = lm[mp_pose.PoseLandmark.RIGHT_ANKLE.value]

                    shoulder_width = abs(l_sh.x - r_sh.x)
                    feet_width = abs(l_an.x - r_an.x)

                    if feet_width < shoulder_width * 1.05:
                        self.current_state = self.STATE_FRONTAL_CHECK
                        self.feet_good_time = 0.0
                        feedback = "Spread your feet WIDER again"
                    else:
                        elapsed_feet = time.time() - self.feet_good_time
                        if elapsed_feet < 2.0:
                            feedback = (
                                f"FEET POSTURE GOOD! Hold... "
                                f"({2.0 - elapsed_feet:.1f}s)"
                            )
                        else:
                            self.current_state = self.STATE_TURN_SIDEWAYS
                            self.sideways_start_time = 0.0
                            feedback = "Now TURN SIDEWAYS"

                # TURN SIDEWAYS
                elif self.current_state == self.STATE_TURN_SIDEWAYS:
                    if is_sideways(lm):
                        if self.sideways_start_time == 0.0:
                            self.sideways_start_time = time.time()
                        elapsed_sideways = time.time() - self.sideways_start_time
                        if elapsed_sideways < 1.5:
                            feedback = (
                                f"Good! Hold sideways... "
                                f"({1.5 - elapsed_sideways:.1f}s)"
                            )
                        else:
                            self.current_state = self.STATE_SQUAT_MODE
                            self.squat_count = 0
                            self.squat_down = False
                            feedback = "Ready! Start your SQUATS"
                    else:
                        self.sideways_start_time = 0.0
                        feedback = "Please turn SIDEWAYS to the camera"

                # SQUAT MODE
                elif self.current_state == self.STATE_SQUAT_MODE:
                    if not is_sideways(lm):
                        feedback = "Turn sideways again to continue"
                    else:
                        knee_angle = get_knee_angle(lm, self.visible_side)
                        knee_angle_display = (
                            f"Knee Angle: {int(knee_angle)} deg "
                            f"({self.visible_side} side)"
                        )

                        if knee_angle <= 90:
                            if not self.squat_down:
                                self.squat_down = True
                                feedback = "GOOD DEPTH! Now stand up"
                            else:
                                feedback = "Hold... now stand up!"
                        else:
                            if self.squat_down and knee_angle > 160:
                                self.squat_count += 1
                                self.squat_down = False
                                feedback = f"REP COUNTED! Total: {self.squat_count}"
                            elif self.squat_down:
                                feedback = "Stand up fully to count rep"
                            else:
                                if knee_angle > 160:
                                    feedback = (
                                        f"Squat down (knee to 90 deg) | "
                                        f"Reps: {self.squat_count}"
                                    )
                                else:
                                    feedback = (
                                        f"Go lower! Need 90 deg | "
                                        f"Reps: {self.squat_count}"
                                    )
        else:
            # no pose
            self.got_full_pose = False
            self.ready_to_correct = False
            self.full_pose_time = 0.0
            self.current_state = self.STATE_FRONTAL_CHECK
            self.feet_good_time = 0.0
            feedback = "No pose detected"

        # overlays on img
        cv2.putText(
            img,
            feedback,
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255),
            2,
        )

        if knee_angle_display:
            cv2.putText(
                img,
                knee_angle_display,
                (30, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 0, 0),
                2,
            )

        state_names = ["FRONTAL CHECK", "FEET GOOD", "TURN SIDEWAYS", "SQUAT MODE"]
        cv2.putText(
            img,
            f"State: {state_names[self.current_state]}",
            (30, 130),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2,
        )

        if self.current_state == self.STATE_SQUAT_MODE:
            cv2.putText(
                img,
                f"Squats: {self.squat_count}",
                (30, 170),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                3,
            )

        # return both annotated image and metadata
        return img, {
            "feedback": feedback,
            "knee_angle": knee_angle_display,
            "state": state_names[self.current_state],
            "squat_count": int(self.squat_count),
        }
