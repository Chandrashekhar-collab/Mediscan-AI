import json
import os

def create_notebook(filename, title, dataset_instructions, class_verification, training_script_path):
    cells = [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [f"# {title}\n", "This notebook executes the training pipeline in Google Colab."]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## 1. Setup & Dependencies"]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": ["!nvidia-smi\n", "!pip install -r requirements.txt\n"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## 2. Dataset Setup & Verification\n", dataset_instructions]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [class_verification]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## 3. Training & Evaluation\n", "This runs the pre-configured Python script which handles patient-level splitting, preprocessing, training, and evaluation metrics."]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [f"!python {training_script_path}"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## 4. Export\n", "Download the `.keras` file and place it in your local MediScan AI `models/` directory."]
        }
    ]
    
    nb = {
        "cells": cells,
        "metadata": {},
        "nbformat": 4,
        "nbformat_minor": 4
    }
    
    with open(filename, 'w') as f:
        json.dump(nb, f, indent=2)
    print(f"Created {filename}")

if __name__ == "__main__":
    os.makedirs("ml_pipelines/notebooks", exist_ok=True)
    
    # 1. CT Hemorrhage
    create_notebook(
        "ml_pipelines/notebooks/Train_Brain_CT_Hemorrhage.ipynb",
        "Brain CT Hemorrhage Training",
        "Upload your kaggle.json and download the RSNA PNG dataset. `!kaggle datasets download jhoward/rsna-hemorrhage-png`",
        "import pandas as pd\nimport sys\ntry:\n    df = pd.read_csv('dataset/train.csv')\n    expected = ['any', 'epidural', 'intraparenchymal', 'intraventricular', 'subarachnoid', 'subdural']\n    for c in expected:\n        if c not in df.columns:\n            print(f'STOP: Missing expected class {c}')\n            sys.exit(1)\n    print('Dataset classes verified.')\nexcept Exception as e:\n    print(f'Error verifying dataset: {e}')",
        "ml_pipelines/brain_ct_hemorrhage/train.py"
    )
    
    # 2. MRI Tumor
    create_notebook(
        "ml_pipelines/notebooks/Train_Brain_MRI_Tumor.ipynb",
        "Brain MRI Tumor Training",
        "Download the Sartaj Brain Tumor Classification dataset from Kaggle.",
        "import os\nimport sys\ntry:\n    classes = os.listdir('dataset/Training')\n    expected = ['glioma_tumor', 'meningioma_tumor', 'no_tumor', 'pituitary_tumor']\n    if sorted(classes) != sorted(expected):\n        print(f'STOP: Actual classes {classes} do not match expected {expected}')\n        sys.exit(1)\n    print('Dataset classes verified.')\nexcept Exception as e:\n    print(f'Error verifying dataset: {e}')",
        "ml_pipelines/brain_mri_tumor/train.py"
    )
    
    # 3. Stroke CT
    create_notebook(
        "ml_pipelines/notebooks/Train_Brain_Stroke_CT.ipynb",
        "Brain Stroke CT Training",
        "Download the Afrash Brain Stroke CT Dataset from Kaggle.",
        "import os\nimport sys\ntry:\n    classes = os.listdir('dataset/')\n    expected = ['Normal', 'Ischemia', 'Bleeding']\n    if not all(e in classes for e in expected):\n        print(f'STOP: Actual classes {classes} missing expected {expected}')\n        sys.exit(1)\n    print('Dataset classes verified.')\nexcept Exception as e:\n    print(f'Error verifying dataset: {e}')",
        "ml_pipelines/brain_stroke_ct/train.py"
    )
