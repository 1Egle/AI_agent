from functions.get_files_info import schema_get_files_info
from functions.get_files_info import schema_get_files_content
from functions.get_files_info import schema_run_python_file
from functions.get_files_info import schema_write_file

if __name__ == "__main__":

    # Test 1: Write to lorem.txt inside working directory
    result1 = schema_get_files_content({'file_path': 'main.py'})
    print(result1)

    # Test 2: Write to pkg/morelorem.txt inside subfolder
    result2 =  schema_get_files_info({'directory': 'pkg'})
    print(result2)

    result3 = schema_run_python_file({'file_path': 'main.py'})
    print(result3)

    result4 = schema_write_file({'file_path': 'main.txt', 'content': 'hello'})
    print(result4)