from abc import ABC, abstractmethod

class IRequest(ABC):
    @property
    def data(self) -> dict:
        pass

    @property
    def files(self) -> dict:
        """Arquivos enviados (multipart), por nome do campo. Vazio se não houver."""
        return {}

class IResponse(ABC):

    @property
    @abstractmethod
    def status_code(self) -> int:
        pass

    @property
    def data(self) -> dict:
        pass