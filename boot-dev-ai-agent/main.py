import os
from dotenv import load_dotenv
from openai import OpenAI
import argparse
from prompt import system_prompt
from call_function import available_functions, call_function
import json

parser = argparse.ArgumentParser(description="Chatbot using OpenAI API")
parser.add_argument("user_prompt", type=str, help="Please enter your prompt for the chatbot.")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

if args.verbose:
    print("User prompt: ", args.user_prompt)

load_dotenv()
# api_key = os.environ.get("OPENROUTER_API_KEY")
openai_api_key = os.environ.get("OPENAI_API_KEY")

if openai_api_key is None:
    raise RuntimeError("One or more required API keys are not set. Add them to your environment or .env file.")

client = OpenAI(
    # base_url="https://openrouter.ai/api/v1",
    api_key=openai_api_key,
)

def call_llm(messages, tools):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
    )
    return response

messages=[
    {"role": "system", "content": system_prompt},
    {"role" : "user", "content" : args.user_prompt}
]

for i in range(20):
    response = call_llm(messages, available_functions)

    if response is not None and response.usage is not None:
        if args.verbose:
            print("Prompt tokens: ", response.usage.prompt_tokens)
            print("Response tokens: ", response.usage.completion_tokens)

        message = response.choices[0].message
        # print(message)
        messages.append({"role": "assistant", "content": response.choices[0].message.content, "tool_calls": response.choices[0].message.tool_calls})

        if not message.tool_calls:
            print(message.content)
            break
        
        for tool_call in message.tool_calls:
            function_args = json.loads(tool_call.function.arguments or "{}")
            result_message = call_function(tool_call, verbose=args.verbose)
            messages.append(result_message)
            print(f" - Function {tool_call.function.name}({tool_call.function.arguments})) returned: {result_message}")
            if len(result_message["content"]) == 0:
                raise RuntimeError(f"Function {tool_call.function.name} returned an empty response.")
            if args.verbose:
                print(f"-> {result_message['content']}")

        if i == 19:
            print("Error: Maximum iterations reached without a final response.")
            exit(1)
    else:
        raise RuntimeError("No response received from the OpenAI API. Please check your API key and network connection.")
