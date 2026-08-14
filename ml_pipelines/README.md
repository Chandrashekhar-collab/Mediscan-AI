# Real ML Models Integration - Training Pipelines

Because medical deep learning models require significant GPU resources and RAM, these training pipelines are designed to be executed in a cloud GPU environment (such as Google Colab, Kaggle, or AWS).

## Cloud Training Instructions (Colab / Kaggle)

1. Upload the `ml_pipelines` folder to your Google Drive or Kaggle Notebook.
2. In Colab, enable GPU acceleration (`Runtime` -> `Change runtime type` -> `T4 GPU`).
3. Install dependencies (`pip install -r requirements.txt`).
4. Execute the relevant dataset download scripts/instructions below.
5. Run the `train.py` script for the specific model.
6. Once training completes, download the generated `.keras` model weights.
7. Place the weights into the MediScan AI `models/` directory locally.

---

## 1. Brain CT Hemorrhage

- **Dataset**: RSNA Intracranial Hemorrhage Detection (Kaggle: `jhoward/rsna-hemorrhage-png` - pre-windowed PNG subset)
- **Modality**: Non-contrast head CT
- **Actual Task**: Multi-label classification
- **Actual Classes**: `epidural`, `intraparenchymal`, `intraventricular`, `subarachnoid`, `subdural`, `any`
- **Preprocessing (CT)**: Original DICOMs require Hounsfield Unit (HU) windowing (Brain, Subdural, Bone mapped to RGB). The selected PNG subset has this pre-applied. Pipeline resizes to `(224, 224, 3)` and normalizes `0-1`.
- **Model Architecture**: DenseNet121 (Binary Crossentropy per class).

## 2. Brain MRI Tumor

- **Dataset**: Kaggle "Brain Tumor Classification (MRI)" (Sartaj dataset)
- **Modality**: Brain MRI
- **Actual Task**: Multi-class classification
- **Actual Classes**: `glioma_tumor`, `meningioma_tumor`, `no_tumor`, `pituitary_tumor`
- **Preprocessing**: Convert to 3-channel, resize to `(224, 224, 3)`, normalize to `0-1`.
- **Model Architecture**: MobileNetV2 (Categorical Crossentropy).

## 3. Brain Stroke CT

- **Dataset**: Kaggle "Brain Stroke CT Dataset"
- **Modality**: Brain CT
- **Actual Task**: Multi-class classification
- **Actual Classes**: `Normal`, `Ischemia`, `Bleeding`
- **Preprocessing**: Resize to `(224, 224, 3)`, normalize to `0-1`.
- **Model Architecture**: DenseNet121 (Categorical Crossentropy).
