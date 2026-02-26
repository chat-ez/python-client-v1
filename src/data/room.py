from data.message import Message

class Room:
    def __init__(self, room_id: str, name: str):
        self.id = room_id
        self.name = name
        self.users: list[str] = []
        self.messages: list[Message] = []

    @classmethod
    def from_dict(cls, data: dict):
        room = cls(
            room_id=data.get("id", ""),
            name=data.get("name", "")
        )
        room.users = data.get("users", [])
        room.messages = [Message.from_dict(m) for m in data.get("messages", [])]
        return room