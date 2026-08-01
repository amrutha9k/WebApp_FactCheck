import pandas as pd
import numpy as np
import pickle
import os
from PIL import Image
from tqdm import tqdm
from sentence_transformers import SentenceTransformer 


DATA_ROOT = './Factify_Refuted_Data/'
CSV_PATH = os.path.join(DATA_ROOT, 'refuted_combined.csv')

def create_embeddings():
    df = pd.read_csv(CSV_PATH)

    print("Loading embedding models...")
    # 'all-MiniLM-L6-v2' for TEXT (produces 384-dim vectors)
    text_embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    # 'clip-ViT-B-32' for IMAGES
    clip_model = SentenceTransformer('clip-ViT-B-32')
    print("models loaded.")

    database_text_embeddings = []
    database_image_embeddings = []
    database_info = []

    print("Generating hybrid embeddings with LOCAL models...")
    for _, row in tqdm(df.iterrows(), total=df.shape[0]):
        claim_text = row['claim']
        claim_image_path = os.path.join(DATA_ROOT, row['split'], 'claim', f"{row['Id']}.jpg")

        if not os.path.exists(claim_image_path):
            print(f"  - WARNING: Image not found for row {row['Id']}, skipping.")
            continue

        try:
            # --- Get TEXT embedding model---
            text_embedding = text_embedding_model.encode(claim_text)

            # --- Get IMAGE embedding using CLIP model ---
            pil_image = Image.open(claim_image_path)
            image_embedding = clip_model.encode(pil_image)
            
            database_text_embeddings.append(text_embedding)
            database_image_embeddings.append(image_embedding)
            database_info.append({
                'id': row['Id'],
                'claim_text': row['claim'],
                'category': row['Category'],
                'evidence_text': row['document'],
                'claim_image_path': claim_image_path,
                'evidence_image_path': os.path.join(DATA_ROOT, row['split'], 'document', f"{row['Id']}.jpg"),
            })

        except Exception as e:
            print(f"  - ERROR: Skipping row {row['Id']} due to an unexpected error: {e}")
    
    
    with open('database_embeddings_local.pkl', 'wb') as f:
        pickle.dump({
            "text_embeddings": np.array(database_text_embeddings),
            "image_embeddings": np.array(database_image_embeddings),
            "info": database_info
        }, f)

    print("Database with local embeddings created successfully!")

if __name__ == '__main__':
    create_embeddings()
