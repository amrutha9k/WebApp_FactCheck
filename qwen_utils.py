from PIL import Image
import requests
import io
import os

def _load_image(image_input):
    if isinstance(image_input, str):
        if image_input.startswith("http"):
            try:
                response = requests.get(image_input)
                response.raise_for_status()
                return Image.open(io.BytesIO(response.content))
            except Exception as e:
                print(f"Error loading image from URL {image_input}: {e}")
                return None
        elif os.path.exists(image_input):
            try:
                return Image.open(image_input)
            except Exception as e:
                print(f"Error loading image from path {image_input}: {e}")
                return None
    elif isinstance(image_input, Image.Image):
        return image_input
    return None

def process_vision_info(messages):
    image_inputs = []
    video_inputs = [] # We don't use video, so this will remain empty
    for msg in messages:
        if msg["role"] == "user" and isinstance(msg["content"], list):
            for item in msg["content"]:
                if item["type"] == "image":
                    image = _load_image(item["image"])
                    if image is not None:
                        image_inputs.append(image)
    return image_inputs, video_inputs