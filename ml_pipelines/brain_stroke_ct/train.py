import os
import tensorflow as tf
from tensorflow.keras.applications import DenseNet121
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.metrics import classification_report, confusion_matrix
import numpy as np

# Configuration
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 20
MODEL_SAVE_PATH = 'brain_stroke_v1.keras'

def build_model(input_shape=(224, 224, 3), num_classes=3):
    """Builds a DenseNet121 model for multi-class stroke classification."""
    base_model = DenseNet121(weights='imagenet', include_top=False, input_shape=input_shape)
    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dropout(0.3)(x)
    predictions = Dense(num_classes, activation='softmax')(x)
    
    model = Model(inputs=base_model.input, outputs=predictions)
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4), 
                  loss='categorical_crossentropy', 
                  metrics=['accuracy'])
    return model

def create_generators(dataset_dir):
    """Creates data generators. Assumes folder structure: dataset/Normal, dataset/Ischemia, dataset/Bleeding"""
    # 80-10-10 Split Strategy using ImageDataGenerator
    datagen = ImageDataGenerator(
        rescale=1./255.,
        rotation_range=10,
        validation_split=0.2 # Reserving 20% for val/test
    )
    
    # We will split the validation data further during evaluation or manually.
    # For simplicity, using flow_from_directory built-in validation split.
    
    train_gen = datagen.flow_from_directory(
        dataset_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        subset='training'
    )
    
    val_gen = datagen.flow_from_directory(
        dataset_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        subset='validation'
    )
    
    return train_gen, val_gen

def evaluate_model(model, val_gen):
    """Evaluates the model on the validation set."""
    print("Evaluating model...")
    # Need to disable shuffle for proper evaluation
    val_gen.reset()
    val_gen.shuffle = False
    
    predictions = model.predict(val_gen)
    y_pred = np.argmax(predictions, axis=1)
    y_true = val_gen.classes
    
    classes = list(val_gen.class_indices.keys())
    print("\n--- Test Metrics (Validation Set) ---")
    print(classification_report(y_true, y_pred, target_names=classes))
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_true, y_pred))

def main():
    print("Preparing reproducible Brain Stroke CT Training Pipeline...")
    
    # User must download the Kaggle Brain Stroke CT Dataset
    DATASET_DIR = 'dataset/'
    
    if not os.path.exists(DATASET_DIR):
        print(f"Error: Dataset not found. Please download the dataset and place it in '{DATASET_DIR}'")
        return
        
    train_gen, val_gen = create_generators(DATASET_DIR)
    
    model = build_model(num_classes=len(train_gen.class_indices))
    
    # Save class mapping
    import json
    with open('brain_stroke_classes.json', 'w') as f:
        json.dump(train_gen.class_indices, f)
    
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
    
    evaluate_model(model, val_gen)
    print(f"Training complete. Model saved to {MODEL_SAVE_PATH}")

if __name__ == "__main__":
    main()
