from abc import ABC, abstractmethod


class BaseUserInterface(ABC):
    @abstractmethod
    def get_sides(self) -> tuple[str, str, str]:
        pass


class ConsoleUserInterface(BaseUserInterface):
    def get_sides(self) -> tuple[str, str, str]:
        raw_a = input("a: ")
        raw_b = input("b: ")
        raw_c = input("c: ")
        return raw_a, raw_b, raw_c
