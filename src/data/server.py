from data.room import Room

class Server:
    def __init__(self, server_id: str, name: str):
        self.id = server_id
        self.name = name
        self.rooms: list[Room] = []
    
    @classmethod
    def from_dict(cls, data: dict):
        server = cls(
            server_id=data.get("id", ""),
            name=data.get("name", "")
        )
        server.rooms = [Room.from_dict(r) for r in data.get("rooms", [])]
        return server