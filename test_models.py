import os
import sys
import numpy as np

# Suppress TF logs for cleaner output
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import tensorflow as tf
from backend.ml.registry import registry
from scripts.inference import PneumoniaInference, BrainHemorrhageInference, BrainTumorInference, StrokeInference

print("="*60)
print(" MEDISCAN AI - TECHNICAL SMOKE TEST")
print(" IMPORTANT: This is a TECHNICAL test only. It verifies that")
print(" models load correctly, accept proper tensors, and output valid")
print(" probabilities. It DOES NOT prove medical performance.")
print("="*60)

# Map modalities to their inference classes for testing
inference_map = {
    "pneumonia_v1": PneumoniaInference,
    "brain_ct_hemorrhage_v1": BrainHemorrhageInference,
    "brain_mri_tumor_v1": BrainTumorInference,
    "brain_stroke_v1": StrokeInference
}

def create_dummy_image(path):
    # Create a simple 224x224 RGB image (JPEG) to simulate an uploaded scan
    import cv2
    dummy_img = np.zeros((224, 224, 3), dtype=np.uint8)
    cv2.imwrite(path, dummy_img)

DUMMY_IMG_PATH = "dummy_test_scan.jpg"
create_dummy_image(DUMMY_IMG_PATH)

models = registry.get_all_models()
for m in models:
    print(f"\nTesting Model: {m.name} ({m.id})")
    print(f"Modality: {m.modality}")
    print(f"Status in Registry: {m.status}")
    
    if m.status == "not_configured":
        print(f"  -> SKIP: Artifact not found at {m.artifact_path}")
        continue
    elif m.status == "model_error":
        print(f"  -> SKIP: Artifact exists but failed Keras load validation.")
        continue
        
    # Status is 'configured'
    engine_cls = inference_map.get(m.id)
    if not engine_cls:
        print(f"  -> ERROR: Inference class not found for {m.id}")
        continue
        
    try:
        engine = engine_cls(m.artifact_path)
        print("  [PASS] Inference Engine Initialized")
        
        result = engine.predict(DUMMY_IMG_PATH)
        print("  [PASS] Preprocessing & Inference Executed")
        
        # Verify probability range
        conf = result["raw_score"]
        if 0.0 <= conf <= 1.0:
            print(f"  [PASS] Probability in valid range (0.0-1.0): {conf:.4f}")
        else:
            print(f"  [FAIL] Probability out of bounds: {conf}")
            
        print(f"  [PASS] Output class mapped: {result['prediction']} (Mapped Confidence: {result['confidence_score']}%)")
        
    except Exception as e:
        print(f"  [FAIL] Error during inference testing: {e}")

# Cleanup
if os.path.exists(DUMMY_IMG_PATH):
    os.remove(DUMMY_IMG_PATH)
    
print("\n" + "="*60)
print(" TECHNICAL SMOKE TEST COMPLETE")
print("="*60)
