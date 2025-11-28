import cv2
import face_recognition
import numpy as np
import os
import pickle
from datetime import datetime
from ..utils.config import Config


class FaceRecognitionSystem:
    def __init__(self):
        self.config = Config()
        self.known_face_encodings = []
        self.known_face_names = []
        self.load_authorized_faces()

    def load_authorized_faces(self):
        """Load authorized face encodings from disk"""
        encodings_file = os.path.join(self.config.MODELS_DIR, 'face_encodings.pkl')
        if os.path.exists(encodings_file):
            with open(encodings_file, 'rb') as f:
                data = pickle.load(f)
                self.known_face_encodings = data['encodings']
                self.known_face_names = data['names']

    def save_authorized_faces(self):
        """Save face encodings to disk"""
        os.makedirs(self.config.MODELS_DIR, exist_ok=True)
        encodings_file = os.path.join(self.config.MODELS_DIR, 'face_encodings.pkl')
        data = {
            'encodings': self.known_face_encodings,
            'names': self.known_face_names
        }
        with open(encodings_file, 'wb') as f:
            pickle.dump(data, f)

    def add_authorized_user(self, image_path, name):
        """Add a new authorized user"""
        image = face_recognition.load_image_file(image_path)
        encodings = face_recognition.face_encodings(image)

        if encodings:
            self.known_face_encodings.append(encodings[0])
            self.known_face_names.append(name)
            self.save_authorized_faces()
            return True
        return False

    def recognize_face(self, frame):
        """Recognize faces in the current frame"""
        # Resize frame for faster processing
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # Find all faces
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        face_names = []
        for face_encoding in face_encodings:
            # See if face matches any known faces
            matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)
            name = "Unknown"

            # Use the known face with the smallest distance to the new face
            face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    name = self.known_face_names[best_match_index]

            face_names.append(name)

        # Scale back up face locations
        face_locations = [(top * 4, right * 4, bottom * 4, left * 4)
                          for (top, right, bottom, left) in face_locations]

        return face_locations, face_names