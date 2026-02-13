import requests

from data.message import Message

# Room
#  id: string
#  name: string
#  users: []
#  messages: []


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


def get_rooms(ip: str):
    try:
        response = requests.get(f"http://{ip}:3000/rooms")
        print(response.status_code, response.json())
        return response.status_code, response.json()
    except Exception as e:
        print(f"Failed to get rooms: {e}")

def create_room(name: str):
    try:
        response = requests.post("http://73.157.2.220:3000/rooms", json={"name": name})
        print(response.status_code, response.json())
        return response.status_code, response.json()
    except Exception as e:
        print(f"Failed to create room: {e}")

def get_messages_for_room(server_id: str, room_id: str):
    try:
        response = requests.get(f"http://{server_id}:3000/rooms/{room_id}/messages")

        # We got messages
        if response.status_code == 200:
                print("Messages retrieved successfully!")
                print(response.json())
                messages_data = response.json()
                messages = [Message.from_dict(m) for m in messages_data["messages"]]
                return response.status_code, messages
        # We got something bad
        return response.status_code, response.json()
    
    except Exception as e:
        # We fucked up
        print(f"Failed to get messages for room: {e}")
        return None, None

def send_message_to_server(server_id: str, room_id: str, user_id: str, message: str):
    user_id = "213403be-8e4d-4354-824b-e030233766dd"

    url = f"http://{server_id}:3000/messages"
    payload = {"user_id": user_id, "room_id": room_id, "content": message}

    print(f"Sending message to server {server_id}, room {room_id}, user {user_id}: {message} with payload {payload}")

    try:
        response = requests.post(url, json=payload)
        # print(response.status_code, response.json())
        print("Status:", response.status_code)
        if response.status_code == 201:
            print("Message sent successfully!")
            status_code, messages = get_messages_for_room(server_id, room_id)  # Refresh messages after sending
            return status_code, messages

        print("Headers:", response.headers)
        print("Text:", repr(response.text))
        return response.status_code, response.json()
    except Exception as e:
        print(f"Failed to send message: {e}")
        return response.status_code, None