import json
from collections import Counter

# Load the DSG JSON file
with open("dsg.json", "r") as file:
    dsg_data = json.load(file)

# Initialize counters for object categories and rooms
object_counts = Counter()
room_count = 0

# Iterate over the list of nodes
for node in dsg_data["nodes"]:
    if isinstance(node, dict):
        # Count objects in Layer 2 with ObjectNodeAttributes
        if node.get("layer") == 2 and node.get("attributes", {}).get("type") == "ObjectNodeAttributes":
            object_name = node["attributes"].get("name", "Unknown")
            object_counts[object_name] += 1

        # Count rooms in Layer 4 with RoomNodeAttributes
        elif node.get("layer") == 4 and node.get("attributes", {}).get("type") == "RoomNodeAttributes":
            room_count += 1

# Print the categorized count of each object type
print("Categorized count of objects in layer 2:")
for obj, count in object_counts.items():
    print(f"{obj}: {count}")

# Print the total number of rooms
print(f"Total number of rooms in layer 4: {room_count}")
