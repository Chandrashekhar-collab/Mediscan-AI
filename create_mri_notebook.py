import json

cells = []

def add_markdown(text):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": [text]})

def add_code(code):
    cells.append({"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [code]})

add_markdown("# 🧠 Brain MRI Tumor - Real Model Training\nThis notebook trains a real MobileNetV2 model on the Kaggle Brain Tumor Classification dataset. Ensure you are running this in Google Colab with a GPU (Runtime -> Change runtime type -> Hardware accelerator: GPU).")

add_markdown("## 1. Setup & GPU Verification")
add_code("!nvidia-smi\nimport tensorflow as tf\nprint('TensorFlow version:', tf.__version__)\nprint('GPU Available:', tf.config.list_physical_devices('GPU'))\n\n# Reproducible random seed\ntf.random.set_seed(42)\nimport numpy as np\nnp.random.seed(42)")

add_markdown("## 2. Dataset Setup\nYou need your `kaggle.json` uploaded to Colab. If you don't have it, go to your Kaggle Account -> Create New API Token, and upload it here.")
add_code("!pip install kaggle -q\nimport os\nif not os.path.exists('/root/.kaggle'):\n    os.makedirs('/root/.kaggle')\n\n# Assuming you uploaded kaggle.json to the current directory in Colab\n!cp kaggle.json /root/.kaggle/ 2>/dev/null || echo 'Please upload kaggle.json first'\n!chmod 600 /root/.kaggle/kaggle.json 2>/dev/null")

add_markdown("Download the Sartaj Brain Tumor dataset from Kaggle:")
add_code("!kaggle datasets download -d sartajbhuvaji/brain-tumor-classification-mri\n!unzip -q brain-tumor-classification-mri.zip -d dataset/")

add_markdown("## 3. Dataset & Class Verification")
add_code("import sys\nimport os\n\ntry:\n    train_classes = os.listdir('dataset/Training')\n    expected = ['glioma_tumor', 'meningioma_tumor', 'no_tumor', 'pituitary_tumor']\n    if sorted(train_classes) != sorted(expected):\n        print(f'STOP: Actual classes {train_classes} do not match expected {expected}')\n        sys.exit(1)\n    print('✅ Dataset classes verified:', train_classes)\n    \n    # Note on patient leakage:\n    print('\\n⚠️ Dataset Limitation Note: This Kaggle dataset does not provide Patient IDs. Patient-level splitting is impossible. We will use the provided Training/Testing folders, but real-world clinical validation would require strict patient-level separation.')\nexcept Exception as e:\n    print(f'Error verifying dataset: {e}')")

add_markdown("## 4. Preprocessing & Data Splits")
add_code("from tensorflow.keras.preprocessing.image import ImageDataGenerator\n\nIMG_SIZE = (224, 224)\nBATCH_SIZE = 32\n\n# We will use Training folder for Train/Validation (80/20 split), and Testing folder for final Evaluation.\ntrain_datagen = ImageDataGenerator(\n    rescale=1./255,\n    rotation_range=15,\n    width_shift_range=0.1,\n    height_shift_range=0.1,\n    validation_split=0.2\n)\n\ntest_datagen = ImageDataGenerator(rescale=1./255)\n\ntrain_gen = train_datagen.flow_from_directory(\n    'dataset/Training',\n    target_size=IMG_SIZE,\n    batch_size=BATCH_SIZE,\n    class_mode='categorical',\n    subset='training',\n    seed=42\n)\n\nval_gen = train_datagen.flow_from_directory(\n    'dataset/Training',\n    target_size=IMG_SIZE,\n    batch_size=BATCH_SIZE,\n    class_mode='categorical',\n    subset='validation',\n    seed=42\n)\n\ntest_gen = test_datagen.flow_from_directory(\n    'dataset/Testing',\n    target_size=IMG_SIZE,\n    batch_size=BATCH_SIZE,\n    class_mode='categorical',\n    shuffle=False # MUST be false for evaluation metrics\n)")

add_markdown("## 5. Model Creation (MobileNetV2)")
add_code("from tensorflow.keras.applications import MobileNetV2\nfrom tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout\nfrom tensorflow.keras.models import Model\n\nbase_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(224, 224, 3))\nx = base_model.output\nx = GlobalAveragePooling2D()(x)\nx = Dropout(0.3)(x)\npredictions = Dense(4, activation='softmax')(x)\n\nmodel = Model(inputs=base_model.input, outputs=predictions)\nmodel.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4), \n              loss='categorical_crossentropy', \n              metrics=['accuracy'])\n\nprint('Model compiled successfully.')")

add_markdown("## 6. Training & Validation")
add_code("from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping\n\nMODEL_SAVE_PATH = 'brain_mri_tumor_v1.keras'\n\ncallbacks = [\n    ModelCheckpoint(MODEL_SAVE_PATH, save_best_only=True, monitor='val_loss'),\n    EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)\n]\n\nhistory = model.fit(\n    train_gen,\n    validation_data=val_gen,\n    epochs=20,\n    callbacks=callbacks\n)")

add_markdown("## 7. Held-Out Test Evaluation & Metrics")
add_code("import numpy as np\nfrom sklearn.metrics import classification_report, confusion_matrix, roc_auc_score\nfrom sklearn.preprocessing import label_binarize\n\nprint('Evaluating model on the held-out test set...')\ntest_gen.reset()\npredictions_raw = model.predict(test_gen)\ny_pred = np.argmax(predictions_raw, axis=1)\ny_true = test_gen.classes\nclasses = list(test_gen.class_indices.keys())\n\nprint('\\n--- Classification Report ---')\nprint(classification_report(y_true, y_pred, target_names=classes))\n\nprint('\\n--- Confusion Matrix ---')\nprint(confusion_matrix(y_true, y_pred))\n\n# ROC-AUC requires one-hot encoded true labels\ntry:\n    y_true_bin = label_binarize(y_true, classes=[0,1,2,3])\n    roc_auc = roc_auc_score(y_true_bin, predictions_raw, average='macro', multi_class='ovr')\n    print(f'\\nROC-AUC Score (Macro): {roc_auc:.4f}')\nexcept Exception as e:\n    print('Could not calculate ROC-AUC:', e)")

add_markdown("## 8. Test Saved Model (Reload & Inference)")
add_code("import cv2\n\n# 1. Reload the exactly saved Keras model to prove it works\nreloaded_model = tf.keras.models.load_model(MODEL_SAVE_PATH)\n\n# 2. Pick a real test image from the dataset\n# Using the first image from 'glioma_tumor' in the testing set\nsample_img_path = 'dataset/Testing/glioma_tumor/image(1).jpg'\n\n# 3. Apply exact preprocessing used by the backend\nimg = cv2.imread(sample_img_path)\nimg = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)\nimg = cv2.resize(img, (224, 224))\nimg = img.astype('float32') / 255.0\nimg = np.expand_dims(img, axis=0)\n\n# 4. Infer\npred = reloaded_model.predict(img)[0]\nmax_idx = np.argmax(pred)\npred_class = classes[max_idx]\nprob = float(pred[max_idx])\n\nprint('\\n--- Reloaded Model Inference Test ---')\nprint(f'Input shape: {img.shape}')\nprint(f'Output probabilities: {pred}')\nprint(f'Probability range valid: {0.0 <= prob <= 1.0}')\nprint(f'Predicted Class: {pred_class}')\nprint(f'Actual Probability: {prob:.4f}')\n\nif 0.0 <= prob <= 1.0:\n    print('✅ Technical Smoke Test Passed.')\nelse:\n    print('❌ Probability bounds failed.')")

add_markdown("## 9. Export / Download\nRun this cell to download the `.keras` model artifact to your local machine.")
add_code("from google.colab import files\nfiles.download(MODEL_SAVE_PATH)")

notebook = {
    "cells": cells,
    "metadata": {},
    "nbformat": 4,
    "nbformat_minor": 4
}

with open("ml_pipelines/notebooks/Train_Brain_MRI_Tumor.ipynb", "w") as f:
    json.dump(notebook, f, indent=2)
print("Notebook successfully generated.")
