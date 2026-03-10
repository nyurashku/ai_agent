import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

def main():

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt",type=str,help="Enter any prompt you'd like!")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError("No env variable or api_key found")

    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for i in range(21):
        model_output = client.models.generate_content(model = "gemini-2.5-flash",
                                                    contents = messages,
                                                    config=types.GenerateContentConfig(tools=[available_functions],system_instruction=system_prompt),
                                                    )
        
        messages.append(model_output.candidates[0].content)

        if not model_output.candidates[0].content.parts[0].function_call:
             print(model_output.candidates[0].content.parts[0].text)
             return

        if not model_output.usage_metadata:
                raise RuntimeError("No usage metadata")
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {model_output.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {model_output.usage_metadata.candidates_token_count}")
        
        function_responses = []
        for function_call in model_output.function_calls:
                
                function_call_result = call_function(function_call, args.verbose)
                
                if not function_call_result.parts:
                    raise Exception("...")
                if function_call_result.parts[0].function_response is None:
                    raise Exception("...")
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("...")
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                
                for part in function_call_result.parts:
                        function_responses.append(part)
            
        messages.append(types.Content(role="user",parts=function_responses))
        
        if i > 20:
            print("Too many iterations, stopping.")
            return
    
                    
            




if __name__ == "__main__":
    main()
