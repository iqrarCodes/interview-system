import cv2
import mediapipe as mp
import numpy as np
import os

mp_face_mesh = mp.solutions.face_mesh

def analyze_emotion(video_path):
    """
    Lightweight emotion detection using MediaPipe Face Mesh landmarks.
    Returns: 'happy', 'sad', 'angry', or 'neutral'
    """
    if not video_path or not os.path.exists(video_path):
        return "neutral"

    cap = cv2.VideoCapture(video_path)
    face_mesh = mp_face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5)

    emotions = []
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)
        
        if results.multi_face_landmarks:
            landmarks = results.multi_face_landmarks[0]
            
            # Key landmark indices (MediaPipe Face Mesh)
            # Mouth corners
            left_mouth = landmarks.landmark[61]
            right_mouth = landmarks.landmark[291]
            # Upper lip midpoint
            upper_lip = landmarks.landmark[13]
            # Lower lip midpoint
            lower_lip = landmarks.landmark[14]
            # Eyebrow inner corners
            left_brow = landmarks.landmark[70]
            right_brow = landmarks.landmark[300]
            
            # Smile detection: mouth width vs. lip separation
            mouth_width = np.linalg.norm([right_mouth.x - left_mouth.x, right_mouth.y - left_mouth.y])
            mouth_open = abs(upper_lip.y - lower_lip.y)
            
            # Brow furrow (distance between eyebrows – smaller means furrowed)
            brow_distance = abs(left_brow.x - right_brow.x)
            
            # Heuristic rules
            if mouth_width > 0.08 and mouth_open < 0.02:
                emotion = "happy"
            elif brow_distance < 0.05 and mouth_open < 0.01:
                emotion = "angry"
            elif mouth_open > 0.025 and mouth_width < 0.06:
                emotion = "sad"
            else:
                emotion = "neutral"
            
            emotions.append(emotion)
    
    cap.release()
    
    if not emotions:
        return "neutral"
    
    # Return most frequent emotion
    from collections import Counter
    return Counter(emotions).most_common(1)[0][0]