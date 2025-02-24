import json
from collections import Counter, defaultdict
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

# Load the DSG (Scene Graph) JSON file
DSG_FILE = "dsg.json"

try:
    with open(DSG_FILE, "r") as f:
        dsg_data = json.load(f)
    print("Scene Graph JSON loaded successfully.")
except Exception as e:
    print(f"Error loading DSG file: {e}")
    exit(1)

# Prepare lookup dictionaries for room-to-object mapping
node_lookup = {node["id"]: node for node in dsg_data["nodes"]}

room_to_areas = defaultdict(list)  # Room ID → Area IDs
area_to_objects = defaultdict(list)  # Area ID → Object IDs
room_to_objects = defaultdict(list)  # Room ID → Object Names
room_adjacency = defaultdict(set)  # Room ID → Connected Room IDs

room_names = {}  # Room ID → Room Name
object_names = {}  # Object ID → Object Name

object_counts = Counter()  # To count occurrences of objects
room_count = 0  # To count total rooms

# Identify rooms, areas, and objects
for node in dsg_data["nodes"]:
    if isinstance(node, dict):
        node_id = node["id"]
        node_layer = node.get("layer")
        attributes = node.get("attributes", {})

        # Identify rooms (Layer 4)
        if node_layer == 4 and attributes.get("type") == "RoomNodeAttributes":
            room_names[node_id] = attributes.get("name", f"Room_{node_id}")
            room_count += 1

        # Identify areas (Layer 3)
        elif node_layer == 3:
            room_to_areas[node_id] = []

        # Identify objects (Layer 2)
        elif node_layer == 2 and attributes.get("type") == "ObjectNodeAttributes":
            object_name = attributes.get("name", f"Object_{node_id}")
            object_names[node_id] = object_name
            object_counts[object_name] += 1

# Process edges to link rooms → areas and areas → objects
for edge in dsg_data.get("edges", []):
    source_id = edge["source"]
    target_id = edge["target"]

    # Room → Area connection
    if source_id in room_names and target_id in room_to_areas:
        room_to_areas[source_id].append(target_id)

    # Area → Object connection
    elif source_id in room_to_areas and target_id in object_names:
        area_to_objects[source_id].append(target_id)

    # Room ↔ Room adjacency connection
    elif source_id in room_names and target_id in room_names:
        room_adjacency[source_id].add(target_id)
        room_adjacency[target_id].add(source_id)  # Since adjacency is bidirectional

# Map rooms to objects through areas
for room_id, area_list in room_to_areas.items():
    for area_id in area_list:
        if area_id in area_to_objects:
            room_to_objects[room_id].extend([object_names[obj_id] for obj_id in area_to_objects[area_id]])

# Print the categorized count of each object type
print("Categorized count of objects in layer 2:")
for obj, count in object_counts.items():
    print(f"{obj}: {count}")

# Print the total number of rooms
print(f"Total number of rooms in layer 4: {room_count}")

# Print final Room Name → Object Names mapping
print("\nRoom Name to Object Names Mappings:")
for room_id, object_list in room_to_objects.items():
    room_name = room_names.get(room_id, f"Room_{room_id}")
    object_names_str = ", ".join(object_list) if object_list else "No objects"
    print(f"{room_name} -> {object_names_str}")

# Print Room Adjacency Information
print("\nRoom Adjacency Mappings:")
for room_id, adjacent_rooms in room_adjacency.items():
    room_name = room_names.get(room_id, f"Room_{room_id}")
    adjacent_room_names = ", ".join([room_names.get(adj, f"Room_{adj}") for adj in adjacent_rooms])
    print(f"{room_name} is adjacent to: {adjacent_room_names}")

# Construct structured prompt for Gemini
prompt = f"""
You are analyzing a 3D scene graph and generating a set of **scene-wide** questions and answers.

**Scene Graph Summary (Layer 2 Objects Only):**
- **Total Objects**: {sum(object_counts.values())}
- **Object Distribution:**
  {', '.join(f'{key}: {value}' for key, value in object_counts.items())}
- **Total Rooms**: {room_count}
- **Room to Object Connections**: {', '.join(f'{room_names.get(room_id, f"Room_{room_id}")}: {", ".join(room_to_objects.get(room_id, []))}' for room_id in room_to_objects)}
- **Room Adjacency**: {', '.join(f'{room_names.get(room_id, f"Room_{room_id}")} ↔ {", ".join(room_names.get(adj, f"Room_{adj}") for adj in adjacent_rooms)}' for room_id, adjacent_rooms in room_adjacency.items())}

**Task:**
Generate **15 structured questions and answers** in JSON format. Each question should focus on:
- **Object Counts** (e.g., "How many chairs are in the scene?")
- **Most Frequent Objects** (e.g., "Which object appears the most?")
- **General Scene Insights** (e.g., "What is the rarest object in the scene?")
- **Object Comparisons** (e.g., "Are there more tables or chairs in the scene?", "Which object is more common: trashcan or couch?")
- **Room Information** (e.g., "How many rooms are in the scene?")
- **Room to Object Connections** (e.g., "What objects are in R(9)?", "Which room has 6 chairs?")
- **Object Counts in Rooms** (e.g., "Which room has 5 chairs?", "How many paintings are in R(0)?")
- **Room Adjacency Questions** (e.g., "Which rooms are connected to R(0)?", "What room is adjacent to R(9)?")

**Output Format:**
{{
    "question": "<generated_question>",
    "answer": "<expected_answer>",
    "category": "Scene graph knowledge",
    "question_id": "{uuid.uuid4()}"
}}
"""

print("Prompt constructed successfully.")

# Function to generate Q&A using Gemini
def generate_scene_qa():
    print("Generating scene-wide QA dataset using Gemini...")

    model = "gemini-2.0-flash-001"

    try:
        # Prepare request contents
        contents = [types.Content(role="user", parts=[types.Part(text=prompt)])]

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

        print("API response received successfully!")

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

# Generate scene-wide QA dataset
qa_dataset = generate_scene_qa()

if qa_dataset:
    print("QA dataset successfully generated. Saving to local file...")

    # Save dataset locally
    try:
        local_file_path = "scene_wide_QA_dataset.json"
        with open(local_file_path, "w") as f:
            json.dump(qa_dataset, f, indent=4)
        print(f"QA dataset saved successfully to local file: {local_file_path}")
    except Exception as e:
        print(f"Error saving dataset locally: {e}")

else:
    print("QA dataset generation failed.")
