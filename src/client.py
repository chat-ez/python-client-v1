import requests


def do_something():
    # response = requests.get("https://api.example.com/data")
    # print(response.status_code, response.json())
    print("Button clicked! Doing something...")

def send_hello():
    try:
        response = requests.get("https://api.example.com/hello")
        print(response.status_code, response.json())
    except Exception as e:
        print(f"Failed to send hello: {e}")