import numpy as np
import cv2
import tensorflow as tf
from PIL import Image
import os
import json


class PneumoniaInference:
    """
    Production-ready inference engine for Pneumonia detection.
    """

    def __init__(self, model_path):
        self.model_path = model_path

        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at {model_path}")

        self.model = tf.keras.models.load_model(
            model_path,
            compile=False
        )

        self.input_shape = (224, 224)

        print(f"Model loaded successfully from {model_path}")

    def preprocess_image(self, image_path):
        img = cv2.imread(image_path)

        if img is None:
            raise ValueError("Could not read image. Please check the file path.")

        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, self.input_shape)
        img = img.astype("float32") / 255.0

        img = np.expand_dims(img, axis=0)

        return img

    def predict(self, image_path):
        processed_img = self.preprocess_image(image_path)

        prediction = self.model.predict(
            processed_img,
            verbose=0
        )[0][0]

        label = "Pneumonia" if prediction > 0.5 else "Normal"

        confidence = (
            float(prediction)
            if label == "Pneumonia"
            else float(1 - prediction)
        )

        return {
            "prediction": label,
            "confidence_score": float(confidence),
            "raw_score": float(prediction)
        }


class BrainHemorrhageInference:
    """
    Inference engine for binary Brain CT hemorrhage classification.

    Model classes:
        NORMAL
        Hemorrhagic

    Model output:
        Single sigmoid probability.

    Interpretation:
        probability >= 0.5 -> Hemorrhagic
        probability < 0.5  -> NORMAL
    """

    def __init__(self, model_path):
        self.model_path = model_path

        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Brain CT model not found at {model_path}"
            )

        self.model = tf.keras.models.load_model(
            model_path,
            compile=False
        )

        self.input_shape = (224, 224)

        print(
            f"Brain CT hemorrhage model loaded successfully "
            f"from {model_path}"
        )

    def preprocess_image(self, image_path):
        img = cv2.imread(image_path)

        if img is None:
            raise ValueError("Could not read image.")

        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, self.input_shape)

        img = img.astype("float32") / 255.0

        return np.expand_dims(img, axis=0)

    def predict(self, image_path):
        processed_img = self.preprocess_image(image_path)

        prediction = self.model.predict(
            processed_img,
            verbose=0
        )[0][0]

        hemorrhage_probability = float(prediction)

        if hemorrhage_probability >= 0.5:
            label = "Hemorrhagic"
            confidence = hemorrhage_probability
        else:
            label = "NORMAL"
            confidence = 1.0 - hemorrhage_probability

        return {
            "prediction": label,
            "confidence_score": float(confidence),
            "raw_score": hemorrhage_probability
        }


class BrainTumorInference:
    """
    Inference engine for Brain MRI Tumor multi-class classification.

    Classes:
        glioma_tumor
        meningioma_tumor
        no_tumor
        pituitary_tumor
    """

    def __init__(self, model_path):
        self.model_path = model_path

        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Brain MRI model not found at {model_path}"
            )

        self.model = tf.keras.models.load_model(
            model_path,
            compile=False
        )

        self.input_shape = (224, 224)

        self.classes = [
            "glioma_tumor",
            "meningioma_tumor",
            "no_tumor",
            "pituitary_tumor"
        ]

        print(
            f"Brain MRI tumor model loaded successfully "
            f"from {model_path}"
        )

    def preprocess_image(self, image_path):
        img = cv2.imread(image_path)

        if img is None:
            raise ValueError("Could not read image.")

        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, self.input_shape)

        img = img.astype("float32") / 255.0

        return np.expand_dims(img, axis=0)

    def predict(self, image_path):
        processed_img = self.preprocess_image(image_path)

        predictions = self.model.predict(
            processed_img,
            verbose=0
        )[0]

        max_idx = int(np.argmax(predictions))

        label = self.classes[max_idx].replace(
            "_",
            " "
        ).title()

        confidence = float(predictions[max_idx])

        return {
            "prediction": label,
            "confidence_score": confidence,
            "raw_score": confidence
        }


class StrokeInference:
    """
    Inference engine for Brain Stroke CT multi-class classification.

    Expected classes:
        Bleeding
        Ischemia
        Normal
    """

    def __init__(self, model_path):
        self.model_path = model_path

        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Brain Stroke model not found at {model_path}"
            )

        self.model = tf.keras.models.load_model(
            model_path,
            compile=False
        )

        self.input_shape = (224, 224)

        self.classes = [
            "Bleeding",
            "Ischemia",
            "Normal"
        ]

        print(
            f"Brain Stroke model loaded successfully "
            f"from {model_path}"
        )

    def preprocess_image(self, image_path):
        img = cv2.imread(image_path)

        if img is None:
            raise ValueError("Could not read image.")

        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, self.input_shape)

        img = img.astype("float32") / 255.0

        return np.expand_dims(img, axis=0)

    def predict(self, image_path):
        processed_img = self.preprocess_image(image_path)

        predictions = self.model.predict(
            processed_img,
            verbose=0
        )[0]

        max_idx = int(np.argmax(predictions))

        label = self.classes[max_idx]

        confidence = float(predictions[max_idx])

        return {
            "prediction": label,
            "confidence_score": confidence,
            "raw_score": confidence
        }