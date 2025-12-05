# jumpjacks_session_simple.py
import cv2
import mediapipe as mp
import numpy as np

class JumpJacksSessionSimple:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.mp_drawing = mp.solutions.drawing_utils

        # rep counting / stage
        self.rep_count = 0
        self.stage = None  # "open" or "close"

    def calculate_angle(self, point1, point2, point3):
        a = np.array(point1)
        b = np.array(point2)
        c = np.array(point3)

        radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(
            a[1] - b[1], a[0] - b[0]
        )
        angle = np.abs(radians * 180.0 / np.pi)
        if angle > 180.0:
            angle = 360 - angle
        return angle

    def get_feedback(self, landmarks, image_width, image_height):
        """
        Example jump‑jack logic:

        - Count a rep when going from closed (feet together, arms down)
          to open (feet apart, arms up) and back to closed.
        - Give simple feedback on arms/feet.
        """
        feedback = []

        # keypoints
        l_ankle = [
            landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE.value].x * image_width,
            landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE.value].y * image_height,
        ]
        r_ankle = [
            landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE.value].x * image_width,
            landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE.value].y * image_height,
        ]
        l_wrist = [
            landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].x * image_width,
            landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].y * image_height,
        ]
        r_wrist = [
            landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST.value].x * image_width,
            landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST.value].y * image_height,
        ]
        l_shoulder = [
            landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].x * image_width,
            landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].y * image_height,
        ]
        r_shoulder = [
            landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x * image_width,
            landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y * image_height,
        ]

        shoulder_width = abs(l_shoulder[0] - r_shoulder[0])
        feet_distance = abs(l_ankle[0] - r_ankle[0])

        feet_open = feet_distance > shoulder_width * 1.2
        feet_closed = feet_distance < shoulder_width * 0.5

        arms_up = (l_wrist[1] < l_shoulder[1]) and (r_wrist[1] < r_shoulder[1])
        arms_down = (l_wrist[1] > l_shoulder[1]) and (r_wrist[1] > r_shoulder[1])

        # Determine phase: open or closed
        if feet_open and arms_up:
            current_phase = "open"
        elif feet_closed and arms_down:
            current_phase = "close"
        else:
            current_phase = "transition"

        # Rep counting: close -> open -> close
        if current_phase == "open":
            if self.stage == "close":
                # half‑rep (closed -> open)
                self.stage = "open"
            feedback.append("OPEN! Now return to closed.")
        elif current_phase == "close":
            if self.stage == "open":
                # finished rep (open -> close)
                self.rep_count += 1
            self.stage = "close"
            feedback.append("Good! Jump to open position.")
        else:
            if self.stage == "open":
                feedback.append("Return to closed (feet together, arms down).")
            else:
                # initial / transition
                if not feet_open and not feet_closed:
                    feedback.append("Jump wider with your feet.")
                if not arms_up and not arms_down:
                    feedback.append("Move your arms fully up or down.")

        return feedback, feet_distance, shoulder_width

    def process_frame(self, frame_bgr):
        """
        Process a single BGR frame, update internal state,
        draw overlays, and return annotated image + info.
        """
        frame = cv2.flip(frame_bgr, 1)

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = self.pose.process(image)

        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        feedback_messages = []
        feet_distance = None
        shoulder_width = None

        if results.pose_landmarks:
            self.mp_drawing.draw_landmarks(
                image, results.pose_landmarks, self.mp_pose.POSE_CONNECTIONS
            )

            feedback_messages, feet_distance, shoulder_width = self.get_feedback(
                results.pose_landmarks.landmark, image.shape[1], image.shape[0]
            )

            cv2.rectangle(image, (0, 0), (320, 110), (0, 0, 0), -1)
            cv2.putText(
                image,
                f"Reps: {self.rep_count}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2,
            )
            cv2.putText(
                image,
                f"Stage: {self.stage}",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2,
            )

            y_offset = 100
            for i, msg in enumerate(feedback_messages):
                cv2.putText(
                    image,
                    msg,
                    (10, y_offset + i * 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 255),
                    2,
                )

        info = {
            "feedback": " | ".join(feedback_messages) if feedback_messages else "",
            "rep_count": int(self.rep_count),
            "stage": self.stage,
            "feet_distance": float(feet_distance) if feet_distance is not None else None,
            "shoulder_width": float(shoulder_width) if shoulder_width is not None else None,
        }
        return image, info
