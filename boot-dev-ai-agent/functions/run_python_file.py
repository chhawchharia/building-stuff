import os
import subprocess

def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir, file_path))

        valid_target_file = os.path.commonpath([working_dir, target_file_path]) == working_dir
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.exists(target_file_path) or not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file_path]
        if args:
            command.extend(args)

        subprocess_result = subprocess.run(
            cwd=working_dir, args=command, capture_output=True, text=True, timeout=30)

        if subprocess_result.returncode != 0:
            return f"Process exited with code {subprocess_result.returncode}."

        output_string = ""
        if subprocess_result.stdout == "" and subprocess_result.stderr == "":
            output_string = "No output produced"
        if subprocess_result.stdout != "":
            output_string += f"STDOUT:{subprocess_result.stdout}"
        if subprocess_result.stderr != "":
            output_string += f"STDERR:{subprocess_result.stderr}"
        return output_string
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes a Python file relative to the working directory and returns its output",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the Python file to execute, relative to the working directory"
                },
                "args": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of arguments to pass to the Python file"
                }
            },
            "required": ["file_path"]
        }
    }
}