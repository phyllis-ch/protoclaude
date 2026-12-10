from abc import ABC, abstractmethod

class BaseClient(ABC):
    @abstractmethod
    def generate(self, messages, tools=None):
        pass
