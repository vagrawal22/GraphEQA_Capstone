import json
from collections import defaultdict

# Load the DSG JSON file
with open("dsg.json", "r") as file:
    dsg_data = json.load(file)

# Prepare lookup dictionaries
node_lookup = {node["id"]: node for node in dsg_data["nodes"]}

room_to_areas = defaultdict(list)  # Room ID → Area IDs
area_to_objects = defaultdict(list)  # Area ID → Object IDs
room_to_objects = defaultdict(list)  # Room ID → Object Names
room_adjacency = defaultdict(set)  # Room ID → Connected Room IDs

# Identify rooms, areas, and objects
room_names = {}  # Room ID → Room Name
object_names = {}  # Object ID → Object Name

for node in dsg_data["nodes"]:
    if isinstance(node, dict):
        node_id = node["id"]
        node_layer = node.get("layer")
        attributes = node.get("attributes", {})

        # Identify rooms (Layer 4)
        if node_layer == 4 and attributes.get("type") == "RoomNodeAttributes":
            room_names[node_id] = attributes.get("name", f"Room_{node_id}")

        # Identify areas (Layer 3)
        elif node_layer == 3:
            room_to_areas[node_id] = []

        # Identify objects (Layer 2)
        elif node_layer == 2 and attributes.get("type") == "ObjectNodeAttributes":
            object_names[node_id] = attributes.get("name", f"Object_{node_id}")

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
