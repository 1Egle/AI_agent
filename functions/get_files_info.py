import os
import subprocess
from google.genai import types
from functions.config import MAX_CHARS
from functions.config import WORKING_DIR

def get_files_info(working_directory, directory="."):
    try:
        # Convert both to absolute paths
        working_abs = os.path.abspath(working_directory)
        full_path = os.path.abspath(os.path.join(working_abs, directory))

        # Make sure directory stays within working directory
        if not os.path.commonpath([working_abs, full_path]) == working_abs:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        # Check if it's a valid directory
        if not os.path.isdir(full_path):
            return f'Error: "{directory}" is not a directory'

        # Build output
        lines = []
        for name in os.listdir(full_path):
            item_path = os.path.join(full_path, name)
            size = os.path.getsize(item_path)
            is_dir = os.path.isdir(item_path)
            lines.append(f"- {name}: file_size={size} bytes, is_dir={is_dir}")

        return "\n".join(lines)

    except Exception as e:
        return f"Error: {e}"


def get_file_content(working_directory, file_path):
    try:
        working_abs = os.path.abspath(working_directory)
        filename = os.path.abspath(os.path.join(working_abs, file_path.lstrip("/")))

        # Check if inside working directory
        if not filename.startswith(working_abs + os.sep):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        # Check if file exists
        if not os.path.isfile(filename):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        # Safe to open now
        with open(filename, "r", encoding="utf-8") as f:
            contents = f.read(MAX_CHARS + 1)

        if len(contents) > MAX_CHARS:
            contents = contents[:MAX_CHARS]
            contents += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'

        return contents

    except Exception as e:
        return f'Error: {e}'
    
def write_file(working_directory, file_path, content):
    try:
        working_abs = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(working_abs, file_path))


        # Allow writing directly inside working directory or its subfolders
        if not abs_file_path.startswith(working_abs):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        directory = os.path.dirname(abs_file_path)
        if not os.path.exists(directory):
            os.makedirs(directory)

        with open(abs_file_path, "w", encoding="utf-8") as f:
            written = f.write(content)  # returns number of characters written
        return f'Successfully wrote to "{file_path}" ({written} characters written)'


    except Exception as e:
        return f"Error: {e}"

def run_python_file(working_directory, file_path, args = []):
    working_abs = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_abs, file_path))

    if not abs_file_path.startswith(working_abs):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.exists(abs_file_path):
        return f'Error: File "{file_path}" not found.'
    
    if not abs_file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    
    try: 
        completed_process = subprocess.run(["python", abs_file_path] + args, cwd = working_abs, capture_output = True, text = True, timeout = 30, check = False)

        stdout = completed_process.stdout.strip()
        stderr = completed_process.stderr.strip()
        exit_code = completed_process.returncode

        output = []

        if stdout:
            output.append(f"STDOUT:\n{stdout}")
        if stderr:
            output.append(f"STDERR:\n{stderr}")
        if exit_code != 0:
            output.append(f"Process exited with code {exit_code}")
        if not output:
            return "No output produced"

        return "\n\n".join(output)
    

    except subprocess.TimeoutExpired:
        return "Error: The script took too long and was stopped (timeout after 30 seconds)."
    except Exception as e:
        return f"Error: An unexpected error occurred: {str(e)}"
    
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the contents of a specific file within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file to read.",
            ),
        },
    ),
)
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run file in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the Python file to run.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional arguments to pass to the script.",
                items=types.Schema(type=types.Type.STRING),
            )
        },
    ),
)
schema_write_file= types.FunctionDeclaration(
    name="write_file",
    description="Write in files in the specified directory, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={

            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, write in file in the working directory itself.",
            ),
            "content": types.Schema(
                type = types.Type.STRING,
                description = "The content to write to the file"
            ),
         },
    ),
)
available_functions = types.Tool(
    function_declarations=[
    schema_get_files_info,
    schema_get_file_content,
    schema_write_file,
    schema_run_python_file,
    ]
)
FUNCTIONS = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python_file,
}

def call_function(function_call_part, verbose=False):
    if verbose:
        print(
            f" - Calling function: {function_call_part.name}({function_call_part.args})"
        )
    else:
        print(f" - Calling function: {function_call_part.name}")
    function_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }
    function_name = function_call_part.name
    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    args = dict(function_call_part.args)
    args["working_directory"] = WORKING_DIR
    function_result = function_map[function_name](**args)
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )
