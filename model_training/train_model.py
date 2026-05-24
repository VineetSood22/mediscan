import os
import numpy as np

# Suppress TensorFlow logs for clean execution
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

def create_synthetic_xray_data(num_samples=100, img_shape=(224, 224, 3)):
    """
    Generates realistic synthetic chest X-ray images (PA views).
    Healthy scans feature dark lung fields, while pneumonia scans include 
    simulated patches of consolidated infiltrates (cloudy gray/white regions).
    """
    images = []
    labels = []
    
    for i in range(num_samples):
        # Base chest canvas (a dark chest cage silhouette)
        canvas = np.zeros((img_shape[0], img_shape[1]), dtype=np.float32)
        # Background rib-cage gradient
        for y in range(img_shape[0]):
            canvas[y, :] = 0.15 + 0.15 * np.sin(np.pi * y / img_shape[0])
            
        # Draw lung fields (two dark oval regions left and right)
        # Left lung
        for y in range(50, 180):
            for x in range(30, 95):
                dist = ((y - 115) / 65)**2 + ((x - 62) / 32)**2
                if dist < 1.0:
                    canvas[y, x] = 0.05 + 0.05 * dist
        # Right lung
        for y in range(50, 180):
            for x in range(125, 190):
                dist = ((y - 115) / 65)**2 + ((x - 157) / 32)**2
                if dist < 1.0:
                    canvas[y, x] = 0.05 + 0.05 * dist
                    
        # Class determination (0: Normal, 1: Pneumonia)
        is_pneumonia = np.random.choice([0, 1])
        
        if is_pneumonia == 1:
            # Place irregular white clouds (consolidations) in lung regions
            # Pick a lung side (left or right)
            side = np.random.choice([62, 157])
            cy = np.random.randint(90, 140)
            cx = side + np.random.randint(-15, 15)
            r = np.random.randint(18, 32)
            
            # Blend opacity into the canvas
            for y in range(max(0, cy - r), min(img_shape[0], cy + r)):
                for x in range(max(0, cx - r), min(img_shape[1], cx + r)):
                    dist = ((y - cy)**2 + (x - cx)**2) / r**2
                    if dist < 1.0:
                        # Opacity is highest in center and fades out
                        opacity = 0.45 * (1.0 - dist)
                        canvas[y, x] = min(0.85, canvas[y, x] + opacity)
                        
            labels.append(1)
        else:
            labels.append(0)
            
        # Add random noise to make it look like a real radiography scan
        noise = np.random.normal(0, 0.02, canvas.shape)
        canvas = np.clip(canvas + noise, 0, 1)
        
        # Convert to 3-channel RGB as expected by most pre-trained and custom models
        rgb_img = np.stack([canvas, canvas, canvas], axis=-1)
        images.append(rgb_img)
        
    return np.array(images), np.array(labels)

def train_and_export_model():
    print("="*60)
    print("Initializing MediScan AI Pneumonia CNN Training Script")
    print("="*60)
    
    try:
        import tensorflow as tf
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout, BatchNormalization
        from tensorflow.keras.optimizers import Adam
        
        # 1. Generate Dataset
        print("--> Generating synthetic chest X-ray image database...")
        X_train, y_train = create_synthetic_xray_data(num_samples=120)
        X_val, y_val = create_synthetic_xray_data(num_samples=30)
        
        # 2. Build CNN Architecture
        print("--> Constructing Deep CNN Classifier...")
        model = Sequential([
            Conv2D(16, (3, 3), activation='relu', input_shape=(224, 224, 3), name="conv2d_0"),
            BatchNormalization(),
            MaxPooling2D((2, 2)),
            
            Conv2D(32, (3, 3), activation='relu', name="conv2d_1"),
            BatchNormalization(),
            MaxPooling2D((2, 2)),
            
            # The last conv layer where we will extract Grad-CAM features
            Conv2D(64, (3, 3), activation='relu', name="conv2d_2"),
            BatchNormalization(),
            MaxPooling2D((2, 2)),
            
            Flatten(),
            Dense(64, activation='relu'),
            Dropout(0.5),
            Dense(1, activation='sigmoid') # Binary classifier: Pneumonia (1) vs Normal (0)
        ])
        
        # Compile Model
        model.compile(
            optimizer=Adam(learning_rate=1e-4),
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        model.summary()
        
        # 3. Train Model
        print("--> Fitting CNN model on medical chest scans...")
        history = model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=3, # Low epochs for fast execution and validation
            batch_size=16
        )
        
        # Print metrics
        final_acc = history.history['accuracy'][-1]
        val_acc = history.history['val_accuracy'][-1]
        print(f"--> Training Complete. Training Acc: {final_acc*100:.2f}%, Validation Acc: {val_acc*100:.2f}%")
        
        # 4. Save Model File
        models_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend", "models")
        os.makedirs(models_dir, exist_ok=True)
        
        model_save_path = os.path.join(models_dir, "pneumonia_model.h5")
        print(f"--> Exporting model structure to: {model_save_path}")
        model.save(model_save_path)
        print("--> CNN model successfully saved!")
        print("="*60)
        
    except ImportError:
        print("\n[!] WARNING: TensorFlow/Keras is not installed in the current environment.")
        print("[!] CNN construction and training skipped. The application backend is designed")
        print("[!] to automatically fallback to the smart OpenCV/NumPy Image Analysis engine.")
        print("[!] To use this training script, run: pip install tensorflow")
        print("="*60)
        
if __name__ == "__main__":
    train_and_export_model()
