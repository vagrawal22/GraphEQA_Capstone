# import json

# def save_json_structure(data, file_path, indent=0, max_depth=3):
#     """Recursively writes the structure of a JSON object to a file with depth limit."""
#     with open(file_path, 'w') as f:
#         def write_structure(data, indent=0, max_depth=3):
#             if max_depth == 0:
#                 f.write("  " * indent + "[...Depth Limit Reached...]\n")
#                 return

#             if isinstance(data, dict):
#                 for key, value in data.items():
#                     f.write("  " * indent + f"{key}:\n")
#                     write_structure(value, indent + 1, max_depth - 1)
#             elif isinstance(data, list):
#                 if data:
#                     f.write("  " * indent + f"[List of {len(data)} items]\n")
#                     for index, item in enumerate(data):
#                         f.write(f"  " * indent + f"Item {index}:\n")
#                         write_structure(item, indent + 1, max_depth - 1)
#                 else:
#                     f.write("  " * indent + "[Empty List]\n")
#             else:
#                 f.write("  " * indent + f"Value: {data}\n")

#         write_structure(data, indent, max_depth)

# # Load your dsg.json file
# json_file_path = 'dsg.json'  # Update the path to your JSON file
# output_file_path = 'dsg_structure_output.txt'  # Update the output file path

# with open(json_file_path, 'r') as f:
#     dsg_data = json.load(f)

# # Save the structure to the output file with a depth limit (e.g., 3)
# save_json_structure(dsg_data, output_file_path, max_depth=3)

# print(f"JSON structure saved to {output_file_path}")

# import json

# def print_top_level_keys(file_path):
#     """Prints the top-level keys of the JSON file."""
#     with open(file_path, 'r') as f:
#         data = json.load(f)
        
#     # Print top-level keys
#     print("Top-level keys in the JSON file:")
#     for key in data.keys():
#         print(f"- {key}")

# # Load your dsg.json file
# json_file_path = 'dsg.json'  # Update the path to your JSON file

# # Print top-level keys
# print_top_level_keys(json_file_path)



import json

def print_next_level_details(file_path, max_list_items=3):
    """Prints second-level details for top-level keys, handling lists by showing a preview."""
    with open(file_path, 'r') as f:
        data = json.load(f)
    
    # Iterate over the top-level keys and print details for each
    for top_level_key, value in data.items():
        print(f"\nDetails under '{top_level_key}':")
        
        # Check if the value is a dictionary
        if isinstance(value, dict):
            for second_level_key in value.keys():
                print(f"  - {second_level_key}: {value[second_level_key]}")
        
        # If the value is a list, print the first few items or a summary
        elif isinstance(value, list):
            print(f"  - [List of {len(value)} items]")
            for i, item in enumerate(value[:max_list_items]):
                print(f"    Item {i + 1}: {item if isinstance(item, dict) else str(item)}")
            if len(value) > max_list_items:
                print(f"    ... {len(value) - max_list_items} more items")
        
        # If the value is a simple value, just indicate that
        else:
            print(f"  - Value: {value}")

# Load your dsg.json file
json_file_path = 'dsg.json'  # Update the path to your JSON file

# Print second-level details with a preview of list items (e.g., max 3 items per list)
print_next_level_details(json_file_path, max_list_items=3)
