import json

# Load the original scene graph JSON
scene_graph_file = "C:\\Users\\Kajal\\Downloads\\dsg_with_keyframes.json"
with open(scene_graph_file, "r") as f:
    scene_graph = json.load(f)

# Extract unique keyframe IDs
keyframe_ids = set()
for node in scene_graph.get("nodes", []):
    keyframe_id = node.get("attributes", {}).get("keyframe_id")
    if keyframe_id is not None:
        keyframe_ids.add(keyframe_id)

print(f"Unique keyframe IDs found: {len(sorted(keyframe_ids))}")
