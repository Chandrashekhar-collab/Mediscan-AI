import os
import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import DenseNet121
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
import json

# Configuration
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 20
CLASSES = ['any', 'epidural', 'intraparenchymal', 'intraventricular', 'subarachnoid', 'subdural']
MODEL_SAVE_PATH = 'brain_ct_hemorrhage_v1.keras'

def build_model(input_shape=(224, 224, 3), num_classes=6):
    """Builds a DenseNet121 model for multi-label classification."""
    base_model = DenseNet121(weights='imagenet', include_top=False, input_shape=input_shape)
    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dropout(0.3)(x)
    predictions = Dense(num_classes, activation='sigmoid')(x) # Sigmoid for multi-label
    
    model = Model(inputs=base_model.input, outputs=predictions)
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4), 
                  loss='binary_crossentropy', 
                  metrics=['accuracy', tf.keras.metrics.AUC(multi_label=True)])
    return model

def create_generators(train_df, val_df, test_df, img_dir):
    """Creates data generators. RSNA images must be pre-windowed (Brain/Subdural/Bone to RGB)."""
    datagen = ImageDataGenerator(rescale=1./255.)
    
    train_gen = datagen.flow_from_dataframe(
        dataframe=train_df,
        directory=img_dir,
        x_col="filename",
        y_col=CLASSES,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="raw" # Raw array for multi-label
    )
    
    val_gen = datagen.flow_from_dataframe(
        dataframe=val_df,
        directory=img_dir,
        x_col="filename",
        y_col=CLASSES,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="raw"
    )
    
    test_gen = datagen.flow_from_dataframe(
        dataframe=test_df,
        directory=img_dir,
        x_col="filename",
        y_col=CLASSES,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="raw",
        shuffle=False
    )
    
    return train_gen, val_gen, test_gen

def evaluate_model(model, test_gen, test_df):
    """Evaluates the model on the test set and calculates real metrics."""
    print("Evaluating model...")
    predictions = model.predict(test_gen)
    y_true = test_df[CLASSES].values
    
    # Calculate ROC-AUC per class
    roc_aucs = {}
    for i, cls in enumerate(CLASSES):
        try:
            roc_aucs[cls] = roc_auc_score(y_true[:, i], predictions[:, i])
        except ValueError:
            roc_aucs[cls] = "Undefined (Only one class in test set)"
    
    print("\n--- Test Metrics ---")
    for cls, auc in roc_aucs.items():
        print(f"ROC-AUC for {cls}: {auc}")
        
    # Threshold at 0.5 for classification report
    y_pred_binary = (predictions > 0.5).astype(int)
    print("\nClassification Report (Threshold=0.5):")
    print(classification_report(y_true, y_pred_binary, target_names=CLASSES))

def main():
    print("Preparing reproducible Brain CT Hemorrhage Training Pipeline...")
    
    # 1. Provide dataset path (User must download Kaggle RSNA subset)
    CSV_PATH = 'dataset/train.csv'
    IMG_DIR = 'dataset/images/'
    
    if not os.path.exists(CSV_PATH):
        print(f"Error: Dataset not found at {CSV_PATH}. Please download the RSNA Kaggle subset.")
        return
        
    df = pd.read_csv(CSV_PATH)
    
    # Ensure patient leakage is avoided (if PatientID exists)
    if 'PatientID' in df.columns:
        patients = df['PatientID'].unique()
        train_p, test_p = train_test_split(patients, test_size=0.2, random_state=42)
        train_p, val_p = train_test_split(train_p, test_size=0.2, random_state=42)
        
        train_df = df[df['PatientID'].isin(train_p)]
        val_df = df[df['PatientID'].isin(val_p)]
        test_df = df[df['PatientID'].isin(test_p)]
    else:
        train_df, test_df = train_test_split(df, test_size=0.2, random_state=42)
        train_df, val_df = train_test_split(train_df, test_size=0.2, random_state=42)
        
    print(f"Data Split: {len(train_df)} train, {len(val_df)} val, {len(test_df)} test.")
    
    train_gen, val_gen, test_gen = create_generators(train_df, val_df, test_df, IMG_DIR)
    
    model = build_model()
    
    callbacks = [
        ModelCheckpoint(MODEL_SAVE_PATH, save_best_only=True, monitor='val_loss'),
        EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)
    ]
    
    print("Starting training...")
    history = model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=EPOCHS,
        callbacks=callbacks
    )
    
    evaluate_model(model, test_gen, test_df)
    print(f"Training complete. Model saved to {MODEL_SAVE_PATH}")

if __name__ == "__main__":
    main()
