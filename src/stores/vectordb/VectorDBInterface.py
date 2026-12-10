from abc import ABC, abstractmethod
from typing import Optional


class VectorDBInterface(ABC):

    @abstractmethod
    def connect(self):
        pass

    @abstractmethod
    def disconnect(self):
        pass

    @abstractmethod
    def list_all_collections(self):
        pass

    @abstractmethod
    def is_collection_existed(self, collection_name: str):
        pass

    @abstractmethod
    def get_collection_info(self, collection_name: str):
        pass

    @abstractmethod
    def delete_collection(self, collection_name: str):
        pass

    @abstractmethod
    def create_collection(
        self,
        collection_name: str,
        embedding_size: int,
        do_reset: bool=False
    ):
        pass

    @abstractmethod
    def insert_one(
        self,
        collection_name: str,
        text: str,
        vector: list[float],
        metadata: Optional[dict] = None,
        record_id: Optional[str] = None
    ):
        pass

    @abstractmethod
    def insert_many(
        self,
        collection_name: str,
        texts: list[str],
        vectors: list[list[float]],
        metadatas: Optional[list[dict]] = None,
        record_ids: Optional[list[str]] = None,
        batch_size: int=50
    ):
        pass

    @abstractmethod
    def search_by_vector(
        self,
        collection_name: str,
        vector: list[float],
        limit: int=5
    ):
        pass
