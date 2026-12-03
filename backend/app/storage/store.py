from functools import lru_cache

from app.config import get_settings
from app.storage.base import FileStore
from app.storage.local import LocalStore


def _local() -> FileStore:
    return LocalStore(get_settings().storage_dir)


STORES = {
    "local": _local,
}


@lru_cache
def get_store() -> FileStore:
    return STORES[get_settings().storage_backend]()