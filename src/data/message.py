# messages': [{'id': 'a72fe7f2-0c35-4b7c-98d0-396060bc7d1e', 'user_id': 'be4da224-11d3-41df-8f1e-cd51b06cb336', 'content': 'Hello everyone!', 'timestamp': 1770966429}, {'id': '6c65feee-de4e-432c-abdc-f98311eadbad', 'user_id': 'eded9199-585c-47fa-8ed6-9935dada6204', 'content': 'Hi Alice!', 'timestamp': 1770966429}]
class Message:
    def __init__(self, message_id: str, user_id: str, content: str, timestamp: int):
        self.id = message_id
        self.user_id = user_id
        self.content = content
        self.timestamp = timestamp

    @staticmethod
    def from_dict(data: dict):
        return Message(
            message_id=data.get("id", ""),
            user_id=data.get("user_id", ""),
            content=data.get("content", ""),
            timestamp=data.get("timestamp", 0)
        )
    
    def __repr__(self):
        return f"Message(id={self.id}, user_id={self.user_id}, content={self.content}, timestamp={self.timestamp})"