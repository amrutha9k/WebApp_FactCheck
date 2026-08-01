### Multimodal Fact-Checking Web Application
### (Local Retrieval + Qwen2.5-VL Reasoning)

import os
import json
import uuid
import torch
from PIL import Image
from flask import Flask, request, jsonify, render_template, send_from_directory, abort


# --- Import the helper script ---
from qwen_utils import process_vision_info
from models import model, processor, db


# --- 1. HELPER FUNCTIONS ---

def generate_with_qwen2_5(messages):
    """Helper to run inference with the Qwen2.5-VL model using the official method."""
    print("\n--- Inside generate_with_qwen2_5 ---")
    try:
        text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        image_inputs, video_inputs = process_vision_info(messages)
        
        processor_kwargs = {'text': [text], 'padding': True, 'return_tensors': "pt"}
        if image_inputs: processor_kwargs['images'] = image_inputs
        if video_inputs: processor_kwargs['videos'] = video_inputs
        
        inputs = processor(**processor_kwargs).to(model.device)

        with torch.no_grad():
            generated_ids = model.generate(**inputs, max_new_tokens=1024)
            generated_ids_trimmed = [out_ids[len(in_ids):] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)]
            decoded_responses = processor.batch_decode(generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False)
            
            if not decoded_responses:
                print("WARN: Model returned an empty list of responses.")
                return ""
            
            response = decoded_responses[0]
            print(f"DEBUG: Final raw response: {response[:150]}...")
            return response
    except Exception as e:
        print(f"FATAL ERROR during Qwen generation: {e}")
        import traceback
        traceback.print_exc()
        return ""

def extract_json_from_response(response_text):
    """Robust helper to extract a JSON object from a model's potentially messy response."""
    try:
        json_start = response_text.find('{')
        json_end = response_text.rfind('}')
        if json_start != -1 and json_end != -1:
            json_str = response_text[json_start:json_end+1]
            return json.loads(json_str)
        else:
            print(f"ERROR: Could not find a JSON object in the response: '{response_text}'")
            return None
    except Exception as e:
        print(f"ERROR: Could not parse JSON. Response: '{response_text}'. Error: {e}")
        return None

# --- 2. CORE CORRECTION LOGIC FUNCTIONS ---

def correct_from_database(evidence_data, user_claim_text, user_image_file=None):
    print("INFO: Correcting from database using Qwen2.5-VL-Instruct...")
    evidence_image_path = evidence_data['evidence_image_path']
    
    # --- ADVANCED PROMPT WITH HIERARCHY OF EVIDENCE
    system_prompt = """
    You are a sophisticated AI fact-checking analyst with expertise in digital forensics. Your task is to resolve conflicts in evidence to determine the ground truth and correct a false claim.

    **Reasoning Instructions (CRITICAL):**
    1.  You will be given 'Verified Evidence Text' and a 'Verified Evidence Image'. These sources may contradict each other.
    2.  **The 'Verified Evidence Text' is the highest authority.** If the text explicitly states that the provided image is doctored, altered, or out of context, you MUST accept the text's conclusion as the ground truth, even if the image visually shows something different.
    3.  **Analyze the Evidence:** First, determine the ground truth by prioritizing the textual evidence over the visual evidence if they conflict.
    4.  **Generate Corrected Claim:** In the `corrected_claim` field of the JSON, write a single sentence that states the **actual truth** as described by the authoritative textual evidence.
    5.  **Generate Explanation:** In the `explanation` field, explain why the user's claim is false. Explicitly mention that the evidence image itself is doctored (if the text says so) and describe the reality of the situation based on the text.
    6.  **Respond ONLY in JSON format** with the keys: 'correction_type', 'corrected_claim', 'explanation'.
    """
    
    user_content_list = [
        {"type": "text", "text": f"**User's False Claim:** \"{user_claim_text}\""},
        {"type": "text", "text": f"\n**Verified Evidence Text:** \"{evidence_data['evidence_text']}\""},
        {"type": "text", "text": "\n**Verified Evidence Image (Ground Truth):**"},
        {"type": "image", "image": evidence_image_path},
    ]

    temp_user_image_path = None
    if user_image_file:
        temp_user_image_path = f"/tmp/{uuid.uuid4()}.jpg"
        user_image_file.seek(0)
        user_image_file.save(temp_user_image_path)
        user_content_list.extend([
            {"type": "text", "text": "\n**Image Submitted by User (for comparison):**"},
            {"type": "image", "image": temp_user_image_path}
        ])
    
    messages = [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_content_list}]
    response_text = generate_with_qwen2_5(messages)
    if temp_user_image_path and os.path.exists(temp_user_image_path):
        os.remove(temp_user_image_path)
        
    data = extract_json_from_response(response_text)
    if data:
        data['sources'] = ["Factify Dataset Internal Evidence"]
        relative_image_path = os.path.relpath(evidence_data['evidence_image_path'], 'Factify_Refuted_Data')
        url_friendly_path = relative_image_path.replace('\\', '/')
        data['evidence_image_url'] = f"/evidence_image/{url_friendly_path}"
        return data
        
    return {"error": "The AI model failed to generate a valid JSON correction from database evidence."}



# --- 3. FLASK APP SETUP ---
app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/check', methods=['POST'])
def check_claim_endpoint():
    user_claim_text = request.form['claim']
    user_image_file = request.files.get('image')
    found_evidence = db.find_claim(user_claim_text, user_image_file)
    if found_evidence:
        print("INFO: Claim found in database. Correcting with local evidence.")
        correction_result = correct_from_database(found_evidence, user_claim_text, user_image_file)
        return jsonify(correction_result)
    else:
        print("Evidence Not Found In The Local DB")
        return jsonify({
        "error": "No matching evidence found."
        }), 404
        

@app.route('/evidence_image/<path:filename>')
def serve_evidence_image(filename):
    directory = os.path.abspath(os.path.join(os.getcwd(), 'Factify_Refuted_Data'))
    try:
        return send_from_directory(directory, filename, as_attachment=False)
    except FileNotFoundError:
        abort(404)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)