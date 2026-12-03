from typing import Protocol


class FileStore(Protocol):
    """Dónde se guardan los ficheros subidos.

    La clave es una ruta relativa, como importaciones/3/auxiliar.xlsx.
    """

    def save(self, key: str, data: bytes) -> None: ...

    def read(self, key: str) -> bytes: ...

    def delete(self, key: str) -> None: ...