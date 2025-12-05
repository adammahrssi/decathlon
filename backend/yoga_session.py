# yoga_session_simple.py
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
    ang = math.degrees(
        math.atan2(cy - by, cx - bx) - math.atan2(ay - by, ax - bx)
    )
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

# pose detectors (copied from your script)
def detect_mountain_pose(lm):
    l_sh = get_landmark(lm, mp_pose.PoseLandmark.LEFT_SHOULDER)
    r_sh = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_SHOULDER)
    l_hip = get_landmark(lm, mp_pose.PoseLandmark.LEFT_HIP)
    r_hip = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_HIP)
    l_ankle = get_landmark(lm, mp_pose.PoseLandmark.LEFT_ANKLE)
    r_ankle = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_ANKLE)
    l_wrist = get_landmark(lm, mp_pose.PoseLandmark.LEFT_WRIST)
    r_wrist = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_WRIST)

    shoulder_width = abs(l_sh.x - r_sh.x)
    feet_together = abs(l_ankle.x - r_ankle.x) < shoulder_width * 0.8
    arms_down = l_wrist.y > l_hip.y and r_wrist.y > r_hip.y

    score = sum([feet_together, arms_down])

    feedback = []
    if not feet_together:
        feedback.append("Bring feet closer together")
    if not arms_down:
        feedback.append("Arms down at your sides")

    return score == 2, feedback

def detect_tpose(lm):
    l_wrist = get_landmark(lm, mp_pose.PoseLandmark.LEFT_WRIST)
    r_wrist = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_WRIST)
    l_sh = get_landmark(lm, mp_pose.PoseLandmark.LEFT_SHOULDER)
    r_sh = get_landmark(lm, mp_pose.PoseLandmark.RIGHT_SHOULDER)

    left_level = abs(l_wrist.y - l_sh.y) < 0.12
    right_level = abs(r_wrist.y - r_sh.y) < 0.12
    left_extended = abs(l_wrist.x - l_sh.x) > 0.15
    right_extended = abs(r_wrist.x - r_sh.x) > 0.15

    score = sum([left_level, right_level, left_extended, right_extended])

    feedback = []
    if not (left_level and right_level):
        feedback.append("Arms at shoulder height")
    if not (left_extended and right_extended):
        feedback.append("Extend arms outward")

    return score == 4, feedback

YOGA_POSES = {
    "MOUNTAIN": {"name": "Mountain Pose", "detect": detect_mountain_pose, "hold_time": 5},
    "TPOSE": {"name": "T-Pose", "detect": detect_tpose, "hold_time": 5},
}

POSE_ORDER = ["MOUNTAIN", "TPOSE"]

class YogaSessionSimple:
    def __init__(self):
        self.pose = mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

        self.STATE_BODY_CHECK = 0
        self.STATE_POSE_INSTRUCTION = 1
        self.STATE_POSE_HOLD = 2
        self.STATE_POSE_COMPLETE = 3

        self.got_full_pose = False
        self.ready_to_start = False
        self.full_pose_time = 0.0

        self.current_state = self.STATE_BODY_CHECK
        self.current_pose_idx = 0
        self.pose_hold_start = 0.0
        self.instruction_start = 0.0
        self.complete_time = 0.0

    def reset(self):
        self.got_full_pose = False
        self.ready_to_start = False
        self.full_pose_time = 0.0
        self.current_state = self.STATE_BODY_CHECK
        self.current_pose_idx = 0
        self.pose_hold_start = 0.0
        self.instruction_start = 0.0
        self.complete_time = 0.0

    def process_frame(self, frame_bgr):
        """
        Process one frame, update state machine, draw overlays.
        Returns (annotated_image, info_dict).
        """
        img_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        results = self.pose.process(img_rgb)
        img = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR)

        feedback = ""
        pose_name = ""
        hold_time_display = ""

        if results.pose_landmarks:
            lm = results.pose_landmarks.landmark

            mp_drawing.draw_landmarks(
                img, results.pose_landmarks, mp_pose.POSE_CONNECTIONS
            )

            if not all_landmarks_visible(lm):
                self.got_full_pose = False
                self.ready_to_start = False
                self.full_pose_time = 0.0
                self.current_state = self.STATE_BODY_CHECK
                feedback = "Please make your FULL BODY visible"
            else:
                if not self.got_full_pose:
                    self.got_full_pose = True
                    self.full_pose_time = time.time()

                elapsed = time.time() - self.full_pose_time
                if elapsed < 2.0:
                    feedback = f"Good! Hold still... ({2.0 - elapsed:.1f}s)"
                else:
                    self.ready_to_start = True

            if self.ready_to_start and self.current_pose_idx < len(POSE_ORDER):
                current_pose_key = POSE_ORDER[self.current_pose_idx]
                current_pose = YOGA_POSES[current_pose_key]
                pose_name = current_pose["name"]

                if self.current_state == self.STATE_BODY_CHECK:
                    self.current_state = self.STATE_POSE_INSTRUCTION
                    self.instruction_start = time.time()

                elif self.current_state == self.STATE_POSE_INSTRUCTION:
                    elapsed_inst = time.time() - self.instruction_start
                    if elapsed_inst < 3.0:
                        feedback = f"Next: {pose_name} - Get ready!"
                    else:
                        self.current_state = self.STATE_POSE_HOLD
                        self.pose_hold_start = 0.0

                elif self.current_state == self.STATE_POSE_HOLD:
                    is_correct, pose_feedback = current_pose["detect"](lm)

                    if is_correct:
                        if self.pose_hold_start == 0.0:
                            self.pose_hold_start = time.time()

                        elapsed_hold = time.time() - self.pose_hold_start
                        remaining = current_pose["hold_time"] - elapsed_hold

                        if remaining > 0:
                            feedback = f"PERFECT! Hold for {remaining:.1f}s"
                            hold_time_display = f"{int(remaining)}s"
                        else:
                            self.current_state = self.STATE_POSE_COMPLETE
                            self.complete_time = time.time()
                    else:
                        self.pose_hold_start = 0.0
                        if pose_feedback:
                            feedback = " | ".join(pose_feedback)

                elif self.current_state == self.STATE_POSE_COMPLETE:
                    feedback = f"{pose_name} COMPLETE! Great job!"
                    if time.time() - self.complete_time > 2.0:
                        self.current_pose_idx += 1
                        self.current_state = self.STATE_BODY_CHECK
                        self.pose_hold_start = 0.0

            elif self.current_pose_idx >= len(POSE_ORDER):
                feedback = "ALL POSES COMPLETE! Well done!"
                pose_name = "Session Complete"

        else:
            self.got_full_pose = False
            self.ready_to_start = False
            self.full_pose_time = 0.0
            self.current_state = self.STATE_BODY_CHECK
            feedback = "No pose detected"

        if pose_name:
            cv2.putText(
                img,
                pose_name,
                (30, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 128, 0),
                2,
            )

        cv2.putText(
            img,
            feedback,
            (30, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255),
            2,
        )

        progress = f"Pose {min(self.current_pose_idx + 1, len(POSE_ORDER))}/{len(POSE_ORDER)}"
        cv2.putText(
            img,
            progress,
            (30, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2,
        )

        if hold_time_display:
            cv2.putText(
                img,
                hold_time_display,
                (img.shape[1] - 100, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.5,
                (0, 255, 255),
                3,
            )

        info = {
            "feedback": feedback,
            "pose_name": pose_name,
            "current_index": int(self.current_pose_idx),
            "total_poses": len(POSE_ORDER),
            "state": int(self.current_state),
        }
        return img, info
