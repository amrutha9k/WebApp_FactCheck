# models.py
import os
import pickle
import torch
from transformers import Qwen2_5_VLForConditionalGeneration, AutoProcessor
from sentence_transformers import SentenceTransformer
from numpy.linalg import norm
import numpy as np
from PIL import Image

print("--- Initializing Models and local evidence Database ---")

# --- 1. CONFIGURATIONS ---
DB_EMBEDDING_PATH = 'database_embeddings_local.pkl' 
QWEN_MODEL_NAME = "Qwen/Qwen2.5-VL-7B-Instruct"

# --- 2. LOAD AI MODELS ---
print("INFO: Initializing Qwen2.5-VL-7B-Instruct model...")
processor = AutoProcessor.from_pretrained(QWEN_MODEL_NAME, trust_remote_code=True)
model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
    QWEN_MODEL_NAME,
    device_map="auto",
    trust_remote_code=True,
    torch_dtype=torch.bfloat16
).eval()
print("INFO: Qwen2.5-VL-7B-Instruct model loaded successfully.")

# --- 3. FACTIFY DATABASE CLASS ---
class FactifyDatabase:
    def __init__(self, pkl_path):
        with open(pkl_path, 'rb') as f:
            data = pickle.load(f)
            self.text_embeddings = data['text_embeddings']
            self.image_embeddings = data['image_embeddings']
            self.info = data['info']
        self.text_embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.clip_model = SentenceTransformer('clip-ViT-B-32')
        print("INFO: Loaded Factify database and local embedding models.")

    def find_claim(self, user_claim_text, user_image_file=None, threshold=0.75, text_weight=0.7, image_weight=0.3):
        user_text_embedding = self.text_embedding_model.encode(user_claim_text)
        text_similarities = np.dot(self.text_embeddings, user_text_embedding) / (norm(self.text_embeddings, axis=1) * norm(user_text_embedding))
        if user_image_file:
            user_image_file.seek(0)
            pil_image = Image.open(user_image_file)
            user_image_embedding = self.clip_model.encode(pil_image)
            image_similarities = np.dot(self.image_embeddings, user_image_embedding) / (norm(self.image_embeddings, axis=1) * norm(user_image_embedding))
            combined_scores = (text_weight * text_similarities) + (image_weight * image_similarities)
        else:
            combined_scores = text_similarities
        best_match_index = np.argmax(combined_scores)
        best_score = combined_scores[best_match_index]
        print(f"INFO: Best hybrid match found with combined score: {best_score:.4f}")
        if best_score > threshold:
            return self.info[best_match_index]
        return None

# --- 4. CREATE SINGLETON INSTANCES ---
db = FactifyDatabase(DB_EMBEDDING_PATH)