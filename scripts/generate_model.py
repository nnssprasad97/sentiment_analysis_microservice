import os
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense

def create_and_save_dummy_model(filepath='app/models/sentiment_model.h5'):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    vocab_size = 10000 
    embedding_dim = 16
    max_len = 128

    model = Sequential([
        Embedding(vocab_size, embedding_dim, input_length=max_len),
        LSTM(32),
        Dense(1, activation='sigmoid')
    ])
    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    model.save(filepath)
    print(f"Dummy sentiment model saved to {filepath}")

if __name__ == '__main__':
    create_and_save_dummy_model()
