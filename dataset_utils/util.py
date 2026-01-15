# Utility functions for the various dataset operations

import json

def load_json_file(path):
    data = None
    file_name = path
    
    # load dataset
    try:
        with open(file_name, 'r') as file:
            data = json.load(file)
    except OSError:
        print(f"[ERROR] Failed to locate/open file: '{file_name}")
        return None

    return data