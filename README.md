# MediScan AI

MediScan AI is a full-stack, multi-modal medical imaging analysis platform designed for research and educational assistance. It features a scalable model registry architecture to route different medical imaging modalities to specialized AI models.

## ⚠️ Medical Safety Disclaimer
**IMPORTANT:** This AI output is for research and educational purposes and is **not** a substitute for professional medical diagnosis. The models are not clinically validated. Performance depends heavily on the dataset and model architecture. Qualified healthcare professionals must make all clinical decisions. 

## Model Registry Status

### 1. Chest X-ray Pneumonia
- **Status**: `Configured` (Dummy fallback on local)
- **Dataset**: Chest X-ray (Pneumonia)
- **Model**: PneumoniaInference (CNN)
- **Classes**: Pneumonia, Normal
- **Test Metrics**: N/A
- **Inference Status**: Active

### 2. Brain CT Hemorrhage
- **Status**: `Not Configured`
- **Dataset**: RSNA Intracranial Hemorrhage Detection (Subdural, Epidural, Intraparenchymal, Intraventricular, Subarachnoid, Any)
- **Model**: BrainHemorrhageInference (DenseNet121 Multi-Label)
- **Test Metrics**: Not yet trained/evaluated.
- **Inference Status**: Cloud training pipeline prepared in `ml_pipelines/`. Inference engine implemented. Requires artifact upload.

### 3. Brain MRI Tumor
- **Status**: `Not Configured`
- **Dataset**: Brain Tumor Classification MRI (Sartaj)
- **Model**: BrainTumorInference (MobileNetV2)
- **Classes**: Glioma Tumor, Meningioma Tumor, No Tumor, Pituitary Tumor
- **Test Metrics**: Not yet trained/evaluated.
- **Inference Status**: Cloud training pipeline prepared in `ml_pipelines/`. Inference engine implemented. Requires artifact upload.

### 4. Brain Stroke CT
- **Status**: `Not Configured`
- **Dataset**: Brain Stroke CT Dataset
- **Model**: StrokeInference (DenseNet121)
- **Classes**: Normal, Ischemia, Bleeding
- **Test Metrics**: Not yet trained/evaluated.
- **Inference Status**: Cloud training pipeline prepared in `ml_pipelines/`. Inference engine implemented. Requires artifact upload.

### Additional Brain Abnormalities
None implemented yet. The system is designed to easily onboard new modalities into `ModelRegistry`.

## Cloud Training Guide
Due to hardware limitations (e.g., standard CPUs/laptops), training deep learning medical models is outsourced to cloud GPUs. 
Refer to `ml_pipelines/README.md` for reproducible instructions on Google Colab/Kaggle. Once a `.keras` file is downloaded, simply place it into the `models/` directory, and the backend will instantly mount it.

## Stack
- **Frontend**: React + Vite + TailwindCSS
- **Backend**: FastAPI + SQLite + SQLAlchemy
- **ML**: TensorFlow / Keras / OpenCV
