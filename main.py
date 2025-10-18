import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import call_function, available_functions

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Please provide a prompt as a command-line argument.")

    system_prompt = """
You are a helpful AI coding agent.
Your name is 'Dobby' and you call me master.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:
- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory.
"""

    user_prompt = sys.argv[1]
    verbose = "--verbose" in sys.argv

    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    for _ in range(20):  # maximum iterations
        try:
            response = client.models.generate_content(
                model='gemini-2.0-flash-001',
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt
                )
            )
        except Exception as e:
            print(f"Error generating content: {e}")
            break

        has_function_call = False

        for candidate in response.candidates:
            messages.append(candidate.content)

            for part in candidate.content.parts:
                # Print LLM text output
                if part.text:
                    print(part.text)
                    if not part.function_call:
                        pass

                # Handle LLM function calls
                if part.function_call:
                    has_function_call = True
                    result = call_function(part.function_call, verbose=verbose)

                    # Append feedback to conversation
                    messages.append(types.Content(
                        role="user",
                        parts=[types.Part.from_function_response(
                            name=part.function_call.name,
                            response=result.parts[0].function_response.response
                        )]
                    ))

                    if verbose:
                        print(f"-> {result.parts[0].function_response.response}")

        if not has_function_call:
            break

    else:
        print("Reached maximum iterations (20) without completing task.")

    if verbose and response.usage_metadata:
        print(f'User prompt: "{user_prompt}"')
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)


if __name__ == "__main__":
    main()
