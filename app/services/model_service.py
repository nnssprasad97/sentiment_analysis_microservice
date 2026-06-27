import os
import tensorflow as tf
import numpy as np

class ModelService:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(ModelService, cls).__new__(cls, *args, **kwargs)
            cls._instance.model = None
            cls._instance.load_model()
        return cls._instance

    def load_model(self):
        model_path = os.getenv('MODEL_PATH', '/app/models/sentiment_model.h5')
        
        if not os.path.exists(model_path):
            print(f"Model not found at {model_path}. Generating dummy model...")
            from scripts.generate_model import create_and_save_dummy_model
            create_and_save_dummy_model(model_path)
            
        print(f"Loading model from {model_path}...")
        self.model = tf.keras.models.load_model(model_path)
        print("Model loaded successfully.")

    def predict(self, text: str):
        # A real model would require tokenization and padding.
        # Since this is a dummy model expecting input shape (1, 128),
        # we will generate dummy padded sequence.
        # E.g., just hash the words to ints
        words = text.lower().split()
        seq = [abs(hash(w)) % 10000 for w in words]
        
        # pad to 128
        max_len = 128
        if len(seq) > max_len:
            seq = seq[:max_len]
        else:
            seq = seq + [0] * (max_len - len(seq))
            
        input_data = np.array([seq])
        prediction = self.model.predict(input_data)
        
        score = float(prediction[0][0])
        sentiment = "positive" if score > 0.5 else "negative"
        return sentiment, score

# Expose a singleton instance
model_service = ModelService()
