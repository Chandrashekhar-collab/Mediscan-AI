import os
import tensorflow as tf
from model import build_pneumonia_model
from tensorflow.keras.preprocessing.image import ImageDataGenerator

def train_model(data_dir, model_save_path):
    """
    Professional training script with data augmentation and callbacks.
    """
    # Configuration
    IMG_SIZE = (224, 224)
    BATCH_SIZE = 32
    EPOCHS = 20
    
    # Data Augmentation for training
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode='nearest',
        validation_split=0.2
    )
    
    # Load datasets
    train_generator = train_datagen.flow_from_directory(
        data_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='binary',
        subset='training'
    )
    
    val_generator = train_datagen.flow_from_directory(
        data_dir,
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='binary',
        subset='validation'
    )
    
    # Build and compile model
    model = build_pneumonia_model(input_shape=(*IMG_SIZE, 3))
    
    # Callbacks
    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(model_save_path, save_best_only=True, monitor='val_loss'),
        tf.keras.callbacks.EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.2, patience=3)
    ]
    
    # Train
    history = model.fit(
        train_generator,
        steps_per_epoch=train_generator.samples // BATCH_SIZE,
        epochs=EPOCHS,
        validation_data=val_generator,
        validation_steps=val_generator.samples // BATCH_SIZE,
        callbacks=callbacks
    )
    
    print(f"Model trained and saved to {model_save_path}")
    return history

def save_dummy_model(model_save_path):
    """
    Saves a dummy model with the correct architecture for testing purposes.
    """
    os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
    model = build_pneumonia_model()
    model.save(model_save_path)
    print(f"Dummy model saved to {model_save_path}")

if __name__ == "__main__":
    # Example usage:
    # train_model('path/to/dataset', 'models/pneumonia_model.h5')
    
    # For this project setup, we'll create a dummy model so the backend can start immediately
    save_dummy_model('models/pneumonia_detection_model.h5')
