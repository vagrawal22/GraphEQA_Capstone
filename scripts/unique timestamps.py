import json

# Load the JSON file
file_path = "C:\\Users\\Kajal\\Downloads\\dsg_with_9_rooms.json"

with open(file_path, "r") as f:
    data = json.load(f)

# Function to count unique timestamps
def count_unique_timestamps(data):
    nodes = data.get("nodes", [])
    
    # Extract unique timestamps
    unique_timestamps = set(node.get("timestamp", 0) for node in nodes)
    
    return len(unique_timestamps), unique_timestamps  # Return count and set of timestamps

# Get unique timestamp count
unique_count, timestamps = count_unique_timestamps(data)

print(f"Total Unique Timestamps: {unique_count}")
