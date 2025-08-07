import face_recognition
import numpy as np
import tempfile
import os


class FaceRecognitionService:
    def extract_embedding(self, file_bytes: bytes) -> list[float]:
        """
        Extracts a 128-d face embedding from an image.
        Raises ValueError if not exactly one face is found.
        """
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        image = face_recognition.load_image_file(tmp_path)
        face_locations = face_recognition.face_locations(image)
        encodings = face_recognition.face_encodings(image, face_locations)
        os.remove(tmp_path)

        if len(encodings) != 1:
            raise ValueError("Image must contain exactly one face")

        return encodings[0].tolist()

face_recognition_service = FaceRecognitionService()
