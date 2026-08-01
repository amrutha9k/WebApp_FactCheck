# Multimodal Fact-Checking Web Application

A Flask-based multimodal fact-checking web application that verifies textual and visual misinformation using a local evidence repository and Qwen2.5-VL. The system retrieves the most relevant evidence through hybrid text-image similarity search and generates evidence-backed corrections using a vision-language model.

---

## Features

- Hybrid multimodal retrieval using text and image embeddings
- Local evidence search over the Factify Refuted Dataset
- Evidence-backed claim correction using Qwen2.5-VL
- Supports both text-only and text + image claims
- Web interface for submitting claims and viewing corrected results
- Displays supporting evidence used during verification

---

## System Architecture

<p align="center">
  <img src="assets/architecture.png" width="700">
</p>

The application follows the pipeline below:

1. User submits a textual claim with an optional image.
2. all-MiniLM-L6-v2 generates text embeddings for the claim.
3. CLIP generates image embeddings (if an image is provided).
4. Hybrid similarity search retrieves the most relevant evidence from the local Factify knowledge base.
5. Qwen2.5-VL analyzes the retrieved evidence and generates:
   - Corrected claim
   - Explanation
   - Supporting evidence

---

## Technology Stack

### Backend
- Flask
- Python

### Machine Learning
- Qwen2.5-VL-7B-Instruct
- Sentence Transformers
- all-MiniLM-L6-v2
- CLIP ViT-B-32

### Data Processing
- NumPy
- Pickle

### Frontend
- HTML
- JavaScript
- Fetch API

---

## Project Structure

```text
FactCheck-WebApp/
│
├── app.py
├── models.py
├── qwen_utils.py
├── requirements.txt
│
├── templates/
│     └── index.html
│
├── static/
│     └── script.js
│
├── Factify_Refuted_Data/
```

---
## Preparing the Embedding Database

This project does not include the precomputed embedding database (`.pkl`) because it is a generated artifact derived from the Factify dataset.

To generate the embedding database:
1. Download and extract the Factify Refuted Dataset.
2. Place the dataset inside the `Factify_Refuted_Data/` directory.
3. Run:

To generate the embedding database:
```bash
python miniLM_create_database_embeddings.py
```

This will generate the embedding database required by the application.

Ensure that the generated `.pkl` filename matches the value of `DB_EMBEDDING_PATH` in `models.py`.
---
## Running the Project

Clone the repository

```bash
git clone https://github.com/amrutha9k/WebApp_FactCheck
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the Flask application

```bash
python app.py
```

Open

```
http://127.0.0.1:5000
```
---

## Acknowledgements

Developed during a research internship on multimodal fact-checking. The project integrates hybrid multimodal retrieval with vision-language reasoning to provide evidence-based misinformation verification.

## License

This repository is intended for educational and research purposes.