import cv2
import mediapipe as mp
import numpy as np
import os

mp_face_mesh = mp.solutions.face_mesh
mp_face_detection = mp.solutions.face_detection

def analyze_face_confidence(video_path):
    """
    Returns a face confidence score (0-100) based on:
    - Face presence ratio (0.4 weight)
    - Eye contact ratio (0.4 weight)
    - Smile score (0.2 weight)
    """
    if not video_path or not os.path.exists(video_path):
        return 50  # neutral fallback

    cap = cv2.VideoCapture(video_path)
    face_mesh = mp_face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5)
    face_detector = mp_face_detection.FaceDetection(min_detection_confidence=0.5)

    total_frames = 0
    face_detected_frames = 0
    eye_contact_frames = 0
    smile_frames = 0

    # Eye landmark indices (approximate center of eyes)
    LEFT_EYE = [33, 133, 157, 158, 159, 160, 161, 173]
    RIGHT_EYE = [362, 263, 387, 386, 385, 384, 398, 466]

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        total_frames += 1
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Face detection (for presence)
        detections = face_detector.process(rgb)
        if detections.detections:
            face_detected_frames += 1

        # Face mesh for landmarks (eye contact & smile)
        mesh_results = face_mesh.process(rgb)
        if mesh_results.multi_face_landmarks:
            landmarks = mesh_results.multi_face_landmarks[0]
            h, w, _ = frame.shape

            # Eye contact: average eye position near center (0.5,0.5)
            left_eye = np.mean([[landmarks.landmark[i].x, landmarks.landmark[i].y] for i in LEFT_EYE], axis=0)
            right_eye = np.mean([[landmarks.landmark[i].x, landmarks.landmark[i].y] for i in RIGHT_EYE], axis=0)
            eye_center = (left_eye + right_eye) / 2
            if abs(eye_center[0] - 0.5) < 0.15 and abs(eye_center[1] - 0.5) < 0.15:
                eye_contact_frames += 1

            # Smile: distance between lip corners
            left_lip = landmarks.landmark[61]
            right_lip = landmarks.landmark[291]
            lip_distance = np.linalg.norm([right_lip.x - left_lip.x, right_lip.y - left_lip.y])
            if lip_distance > 0.05:
                smile_frames += 1

    cap.release()

    if total_frames == 0:
        return 50

    face_ratio = face_detected_frames / total_frames
    eye_ratio = eye_contact_frames / total_frames
    smile_ratio = smile_frames / total_frames

    # Weighted score (0-100)
    score = (face_ratio * 0.4 + eye_ratio * 0.4 + smile_ratio * 0.2) * 100
    return int(np.clip(score, 0, 100))