import os
from config import MAX_CHARS

def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        working_dir = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir, file_path))

        valid_target_file = os.path.commonpath([working_dir, target_file_path]) == working_dir
        if not valid_target_file:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_file_path, "r") as file:
            content_string = file.read(MAX_CHARS)  # Read up to MAX_CHARS characters
            if file.read(1):
                content_string += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        return content_string
    except Exception as e:
        return f"Error: {str(e)}"

schema_get_file_content = {
    "type": "function",
    "function": {
        "name": "get_file_content",
        "description": "Reads the content of a specified file relative to the working directory, returning up to a maximum number of characters",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file to read, relative to the working directory"
                }
            },
            "required": ["file_path"]
        }
    }
}