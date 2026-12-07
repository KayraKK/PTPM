from abc import ABC, abstractmethod


class BaseExternalService(ABC):
    @abstractmethod
    def send_data(self, result: str) -> bool:
        pass


class EmailExternalService(BaseExternalService):
    def send_data(self, result: str) -> bool:
        print(f"[External Server] Отправлено: {result}")
        return True
