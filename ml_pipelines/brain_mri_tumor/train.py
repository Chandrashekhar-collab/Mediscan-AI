import os
import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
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
MODEL_SAVE_PATH = 'brain_mri_tumor_v1.keras'

def build_model(input_shape=(224, 224, 3), num_classes=4):
    """Builds a MobileNetV2 model for multi-class classification."""
    base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=input_shape)
    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dropout(0.3)(x)
    predictions = Dense(num_classes, activation='softmax')(x)
    
    model = Model(inputs=base_model.input, outputs=predictions)
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4), 
                  loss='categorical_crossentropy', 
                  metrics=['accuracy'])
    return model

def create_generators(train_dir, test_dir):
    """Creates data generators. Assumes folder structure: train/class_name, test/class_name"""
    train_datagen = ImageDataGenerator(
        rescale=1./255.,
        rotation_range=15,
        width_shift_range=0.1,
        height_shift_range=0.1,
        validation_split=0.2 # 20% validation split from training set
    )
    
    test_datagen = ImageDataGenerator(rescale=1./255.)
    
    train_gen = train_datagen.flow_from_directory(
        train_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        subset='training'
    )
    
    val_gen = train_datagen.flow_from_directory(
        train_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        subset='validation'
    )
    
    test_gen = test_datagen.flow_from_directory(
        test_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode="categorical",
        shuffle=False
    )
    
    return train_gen, val_gen, test_gen

def evaluate_model(model, test_gen):
    """Evaluates the model on the test set."""
    print("Evaluating model...")
    predictions = model.predict(test_gen)
    y_pred = np.argmax(predictions, axis=1)
    y_true = test_gen.classes
    
    classes = list(test_gen.class_indices.keys())
    print("\n--- Test Metrics ---")
    print(classification_report(y_true, y_pred, target_names=classes))
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_true, y_pred))

def main():
    print("Preparing reproducible Brain MRI Tumor Training Pipeline...")
    
    # User must download the Sartaj Kaggle Dataset or equivalent
    TRAIN_DIR = 'dataset/Training/'
    TEST_DIR = 'dataset/Testing/'
    
    if not os.path.exists(TRAIN_DIR) or not os.path.exists(TEST_DIR):
        print(f"Error: Dataset not found. Please download the dataset and place it in 'dataset/'")
        return
        
    train_gen, val_gen, test_gen = create_generators(TRAIN_DIR, TEST_DIR)
    
    model = build_model(num_classes=len(train_gen.class_indices))
    
    # Save class mapping
    import json
    with open('brain_mri_tumor_classes.json', 'w') as f:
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
    
    evaluate_model(model, test_gen)
    print(f"Training complete. Model saved to {MODEL_SAVE_PATH}")

if __name__ == "__main__":
    main()
