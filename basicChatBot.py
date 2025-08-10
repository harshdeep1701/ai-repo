import os
import json
import logging
import requests
from dotenv import load_dotenv
from openai import OpenAI
from conditionToEmojie import condition_code_to_emoji

# ------------------- Setup -------------------
def setup():
    load_dotenv()
    logging.basicConfig(
        filename="chat.log",
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    api_key = os.getenv("OPENAI_API_KEY")
    client = OpenAI(api_key=api_key)
    return client

MODEL = "gpt-4.1-mini"
MEMORY_FILE = "memory.json"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather_report",
            "description": "Get current weather report for a specified city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The city to get the weather for."
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather_report_current_location",
            "description": "Get current weather report for current city based on IP.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_public_ip",
            "description": "Get current user's public IP.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    }
]

# ------------------- Memory -------------------
def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return [{"role": "system", "content": "You are a helpful AI assistant."}]

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

# ------------------- Weather -------------------
def get_weather_api_key():
    return os.getenv("WEATHER_API_KEY")

def fetch_weather_data(url):
    try:
        logging.info(f"Calling weather API: {url}")
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        logging.error(f"Weather API error: {e}")
        return None

def format_weather(data):
    try:
        weather = data["current"]["condition"]["text"]
        temp = data["current"]["temp_c"]
        feels_like = data["current"]["feelslike_c"]
        humidity = data["current"]["humidity"]
        city = data["location"]["name"]
        icon_code = int(data["current"]["condition"]["code"])
        icon = condition_code_to_emoji(icon_code)
        return f"{icon}  Weather in {city}:\n- Condition: {weather}\n- Temperature: {temp}°C (feels like {feels_like}°C)\n- Humidity: {humidity}%"
    except Exception as e:
        logging.error(f"Error formatting weather: {e}")
        return "Sorry, there was an error retrieving the weather."

def get_weather_report(city):
    key = get_weather_api_key()
    if not city:
        return get_weather_report_current()
    url = f"https://api.weatherapi.com/v1/current.json?q={city}&key={key}"
    data = fetch_weather_data(url)
    logging.info(f"Weather data for {city}: {data}")
    return format_weather(data) if data else "Sorry, there was an error retrieving the weather."

def get_weather_report_current():
    key = get_weather_api_key()
    url = f"https://api.weatherapi.com/v1/current.json?q=auto:ip&key={key}"
    data = fetch_weather_data(url)
    logging.info(f"Weather data without city:  {data}")
    return format_weather(data) if data else "Sorry, there was an error retrieving the weather."

# ------------------- IP -------------------
def get_public_ip():
    key = get_weather_api_key()
    url = f"http://api.weatherapi.com/v1/ip.json?q=auto:ip&key={key}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        ip = response.json()["ip"]
        return f"Your public IP address is: {ip}"
    except Exception as e:
        logging.error(f"Error getting public IP: {e}")
        return "Unable to fetch public IP address at the moment."

# ------------------- Chat -------------------
def handle_tool_call(tool_call):
    tool_name = tool_call.function.name
    tool_args = json.loads(tool_call.function.arguments)
    if tool_name == "get_weather_report":
        return get_weather_report(tool_args.get("city"))
    elif tool_name == "get_weather_report_current_location":
        return get_weather_report_current()
    elif tool_name == "get_public_ip":
        return get_public_ip()
    return "Unknown tool requested."

def get_response(user_input, chat_history, client):
    chat_history.append({"role": "user", "content": user_input})
    response = client.chat.completions.create(
        model=MODEL,
        messages=chat_history,
        temperature=0.7,
        tools=TOOLS,
        tool_choice="auto",
    )
    choice = response.choices[0]
    if choice.message.tool_calls:
        result = handle_tool_call(choice.message.tool_calls[0])
        chat_history.append({"role": "assistant", "content": result})
    else:
        result = choice.message.content.strip()
        chat_history.append({"role": "assistant", "content": result})
    logging.info(f"User: {user_input}")
    logging.info(f"Agent: {result}")
    save_memory(chat_history)
    return result

# ------------------- Main -------------------
def main():
    client = setup()
    chat_history = load_memory()
    print("🤖 AI Chatbot Agent. Type 'exit' to quit.\n")
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break
        reply = get_response(user_input, chat_history, client)
        print(f"Agent: {reply}\n")

if __name__ == "__main__":
    main()