import json
import re
import os
from google import genai
from google.genai import types
import uuid

print("Starting script...")

# Initialize Gemini API Client
try:
    client = genai.Client(
        vertexai=True,
        project="206883354443",
        location="us-central1",
    )
    print("Gemini Client initialized successfully!")
except Exception as e:
    print(f"Error initializing Gemini Client: {e}")
    exit(1)

# Local base directory where images are stored
BASE_DIR = "/Users/vaniagrawal/Desktop/VA/UCLA/Capstone/Hydra/output_images"

# Target scene ID
TARGET_SCENE_ID = "004080"

# List image files for the target scene in left, right, and seg subfolders
def get_target_scene_images():
    """Retrieve file paths for left, right, and seg images of the target scene."""
    subfolders = ["left", "right", "seg"]
    image_files = {}

    for subfolder in subfolders:
        folder_path = os.path.join(BASE_DIR, subfolder)
        if os.path.isdir(folder_path):
            # Search for the target scene image in this folder
            for filename in os.listdir(folder_path):
                if filename.endswith((".jpg", ".jpeg", ".png")) and TARGET_SCENE_ID in filename:
                    image_files[subfolder] = os.path.join(folder_path, filename)

    return image_files

scene_images = get_target_scene_images()

if not scene_images:
    print(f"No images found for scene {TARGET_SCENE_ID}. Exiting...")
    exit(1)

print(f"Found images for scene {TARGET_SCENE_ID}: {scene_images}")

# Load example questions from OpenEQA dataset
try:
    with open("hm3d_sample_questions.json", "r") as f:
        eqa_samples = json.load(f)[:10]  # Using 10 example questions
    print(f"Loaded {len(eqa_samples)} sample questions")
except Exception as e:
    print(f"Error loading OpenEQA dataset: {e}")
    exit(1)

# Define input categories
categories = [
    "object recognition",
    "attribute recognition",
    "spatial understanding"
]
print("Categories defined.")

# Function to generate QA dataset for a single scene
def generate_qa_for_scene():
    print(f"Generating QA dataset for scene {TARGET_SCENE_ID}...")

    model = "gemini-2.0-flash-001"

    # Construct the prompt
    prompt = f"""
    You are generating a question-answer dataset for uHumans2 using the following:
    - Scene images: {scene_images}
    - Categories: {categories}
    - Example questions from OpenEQA dataset: {eqa_samples}

    Generate 10 questions in JSON format, following this structure:
    {{
        "question": "<generated_question>",
        "answer": "<expected_answer>",
        "category": "<one_of:{categories}>",
        "question_id": "<generated_unique_id>",
        "episode_history": "{TARGET_SCENE_ID}"
    }}
    """

    print(f"Prompt prepared. Fetching images locally...")

    # Load images locally and prepare for Gemini API
    image_parts = []
    for img_path in scene_images.values():
        with open(img_path, "rb") as img_file:
            img_bytes = img_file.read()

        image_parts.append(types.Part(inline_data=types.Blob(mime_type="image/jpeg", data=img_bytes)))

    print(f"Images successfully loaded for scene {TARGET_SCENE_ID}.")

    try:
        # Prepare request contents
        contents = [types.Content(role="user", parts=[types.Part(text=prompt)] + image_parts)]

        generate_content_config = types.GenerateContentConfig(
            temperature=1,
            top_p=0.95,
            max_output_tokens=8192,
            response_modalities=["TEXT"]
        )

        response_text = ""

        # Collect and concatenate chunks correctly
        for chunk in client.models.generate_content_stream(
            model=model,
            contents=contents,
            config=generate_content_config,
        ):
            if chunk.candidates and chunk.candidates[0].content.parts:
                for part in chunk.candidates[0].content.parts:
                    if part.text:
                        response_text += part.text

        print(f"API response received successfully!")

        # Check if response_text is empty before parsing
        if not response_text.strip():
            print("Error: Received empty response from API.")
            return None

        # Validate and clean JSON response
        response_text = response_text.strip("```")  # Remove markdown formatting if present
        response_text = response_text.replace("json\n", "").strip()  # Handle "json\n" prefix

        qa_data = json.loads(response_text)  # Convert output to JSON

        return qa_data

    except json.JSONDecodeError as e:
        print(f"Error parsing JSON response: {e}")
        print("Response text:", response_text)  # Debugging output
        return None
    except Exception as e:
        print(f"Error during API call: {e}")
        return None

# Generate dataset for the target scene
qa_dataset = generate_qa_for_scene()

if qa_dataset:
    print("QA dataset successfully generated. Saving to local file...")

    # Save locally
    try:
        local_file_path = f"uHumans2_QA_dataset_{TARGET_SCENE_ID}.json"
        with open(local_file_path, "w") as f:
            json.dump(qa_dataset, f, indent=4)
        print(f"QA dataset saved successfully to local file: {local_file_path}")
    except Exception as e:
        print(f"Error saving dataset locally: {e}")

else:
    print("QA dataset generation failed.")
