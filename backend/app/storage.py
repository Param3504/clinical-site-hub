from typing import Protocol


class ImageStore(Protocol):
    def upload_url(self, client_id: int, filename: str, content_type: str) -> dict: ...


class UnconfiguredStore:
    def upload_url(self, client_id: int, filename: str, content_type: str) -> dict:
        raise NotImplementedError("Image storage is not configured yet")


store: ImageStore = UnconfiguredStore()
