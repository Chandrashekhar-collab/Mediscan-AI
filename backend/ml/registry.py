import os
from pydantic import BaseModel
from typing import List, Optional

# TensorFlow is used to validate model files when the registry starts.
try:
    import tensorflow as tf
except ImportError:
    tf = None


class ModelInfo(BaseModel):
    id: str
    name: str
    version: str
    modality: str
    body_region: str
    supported_input: str
    classes: List[str]
    status: str  # "configured", "not_configured", or "model_error"
    purpose: str
    artifact_path: Optional[str] = None
    artifact_format: Optional[str] = None


class ModelRegistry:
    def __init__(self):
        self.models = {}

    def register(self, model_info: ModelInfo):
        # 1. Check whether the model file exists.
        if (
            not model_info.artifact_path
            or not os.path.exists(model_info.artifact_path)
        ):
            model_info.status = "not_configured"

        else:
            # 2. Verify that the model is a valid TensorFlow/Keras model.
            if tf is None:
                model_info.status = "model_error"

            else:
                try:
                    tf.keras.models.load_model(
                        model_info.artifact_path,
                        compile=False
                    )

                    model_info.status = "configured"

                except Exception as e:
                    print(
                        f"Registry: Failed to load model "
                        f"{model_info.id} at "
                        f"{model_info.artifact_path}. "
                        f"Error: {e}"
                    )

                    model_info.status = "model_error"

        self.models[model_info.modality] = model_info

    def get_model(self, modality: str) -> Optional[ModelInfo]:
        return self.models.get(modality)

    def get_all_models(self) -> List[ModelInfo]:
        return list(self.models.values())


# ============================================================
# GLOBAL MODEL REGISTRY
# ============================================================

registry = ModelRegistry()


# ============================================================
# 1. CHEST X-RAY — PNEUMONIA
# ============================================================

registry.register(
    ModelInfo(
        id="pneumonia_v1",
        name="Pneumonia Detection CNN",
        version="v1.0",
        modality="Chest X-ray",
        body_region="Chest",
        supported_input="Chest X-ray (JPG/PNG)",
        classes=[
            "Pneumonia",
            "Normal"
        ],
        status="not_configured",
        purpose="Educational / research assistance",
        artifact_path="models/pneumonia_detection_model.h5",
        artifact_format="h5"
    )
)


# ============================================================
# 2. BRAIN CT — HEMORRHAGE
# ============================================================

registry.register(
    ModelInfo(
        id="brain_ct_hemorrhage_v1",
        name="Brain CT Hemorrhage Model",
        version="v1.0",
        modality="Brain CT",
        body_region="Brain",
        supported_input="Brain CT (JPG/PNG)",
        classes=[
            "NORMAL",
            "Hemorrhagic"
        ],
        status="not_configured",
        purpose="Educational / research assistance",
        artifact_path="models/brain_ct_hemorrhage_v1.keras",
        artifact_format="keras"
    )
)


# ============================================================
# 3. BRAIN MRI — TUMOR
# ============================================================

registry.register(
    ModelInfo(
        id="brain_mri_tumor_v1",
        name="Brain MRI Tumor Model",
        version="v1.0",
        modality="Brain MRI",
        body_region="Brain",
        supported_input="Brain MRI (JPG/PNG)",
        classes=[
            "glioma_tumor",
            "meningioma_tumor",
            "no_tumor",
            "pituitary_tumor"
        ],
        status="not_configured",
        purpose="Educational / research assistance",
        artifact_path="models/brain_mri_tumor_v1.keras",
        artifact_format="keras"
    )
)


# ============================================================
# 4. BRAIN STROKE CT
# ============================================================

registry.register(
    ModelInfo(
        id="brain_stroke_v1",
        name="Brain Stroke Analysis Model",
        version="v1.0",
        modality="Brain Stroke CT",
        body_region="Brain",
        supported_input="Brain CT (JPG/PNG)",
        classes=[
            "Normal",
            "Ischemia",
            "Bleeding"
        ],
        status="not_configured",
        purpose="Educational / research assistance",
        artifact_path="models/brain_stroke_v1.keras",
        artifact_format="keras"
    )
)