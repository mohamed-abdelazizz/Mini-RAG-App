from ..VectorDBInterface import VectorDBInterface
from ..VectorDBEnums import DistanceMethodEnums
from qdrant_client import QdrantClient, models
from typing import Optional
import logging


class QdrantDBProvider(VectorDBInterface):

    def __init__(
        self,
        db_path: str,
        distance_method: str
    ):

        self.client = None
        self.db_path = db_path
        self.distance_method = None

        if distance_method == DistanceMethodEnums.COSINE.value:
            self.distance_method = DistanceMethodEnums.COSINE.value

        elif distance_method == DistanceMethodEnums.DOT.value:
            self.distance_method = DistanceMethodEnums.DOT.value

        elif distance_method == DistanceMethodEnums.EUCLID.value:
            self.distance_method = DistanceMethodEnums.EUCLID.value

        elif distance_method == DistanceMethodEnums.MANHATTAN.value:
            self.distance_method = DistanceMethodEnums.MANHATTAN.value

        self.logger = logging.getLogger(__name__)

    def connect(self):
        self.client = QdrantClient(path=self.db_path)

    def disconnect(self):
        self.client = None

    def list_all_collections(self):
        return self.client.get_collections()

    def is_collection_existed(self, collection_name: str):
        return self.client.collection_exists(collection_name=collection_name)

    def get_collection_info(self, collection_name: str):
        if self.is_collection_existed(collection_name=collection_name):
           return self.client.get_collection(collection_name=collection_name)

    def delete_collection(self, collection_name: str):
        if self.is_collection_existed(collection_name=collection_name):
            return self.client.delete_collection(collection_name=collection_name)

    def create_collection(
        self,
        collection_name: str,
        embedding_size: int,
        do_reset: bool=False
    ):

        if do_reset:
            _ = self.delete_collection(collection_name=collection_name)

        if not self.is_collection_existed(collection_name=collection_name):
            _ = self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=embedding_size,
                    distance=self.distance_method
                )
            )

            return True

        return False

    def insert_one(
        self,
        collection_name: str,
        text: str,
        vector: list[float],
        metadata: Optional[dict] = None,
        record_id: Optional[str] = None
    ):

        if not self.is_collection_existed(collection_name=collection_name):
            self.logger.error(f"Can not insert new record to non-existed collection: {collection_name}")
            return False

        try:
            _ = self.client.upload_records(
                collection_name=collection_name,
                records=[
                    models.Record(
                        **({"id": record_id} if record_id is not None else {}),
                        vector=vector,
                        payload={
                            "text": text,
                            "metadata": metadata
                        }
                    )
                ]
            )

        except Exception as e:
            self.logger.error(f"Error while inserting batch: {e}")
            return False

        return True

    def insert_many(
        self,
        collection_name: str,
        texts: list[str],
        vectors: list[list[float]],
        metadatas: Optional[list[dict]] = None,
        record_ids: Optional[list[str]] = None,
        batch_size: int=50
    ):

        if not self.is_collection_existed(collection_name=collection_name):
            self.logger.error(f"Can not insert new records to non-existed collection: {collection_name}")
            return False

        if metadatas is None:
            metadatas = [None] * len(texts)

        if record_ids is None:
            record_ids = [None] * len(texts)

        for i in range(0, len(texts), batch_size):

            batch_texts = texts[i:i+batch_size]
            batch_vectors = vectors[i:i+batch_size]
            batch_metadatas = metadatas[i:i+batch_size]
            batch_record_ids = record_ids[i:i+batch_size]

            batch_records = [
                models.Record(
                    **({"id": record_id} if record_id is not None else {}),
                    vector=vector,
                    payload={
                        "text": text,
                        "metadata": metadata
                    }
                )
                for text, vector, metadata, record_id in zip(batch_texts, batch_vectors, batch_metadatas, batch_record_ids, strict=True)
            ]


            try:
                self.client.upload_records(
                    collection_name=collection_name,
                    records=batch_records
                )

            except Exception as e:
                self.logger.error(f"Error while inserting batch: {e}")
                return False

        return True

    def search_by_vector(
        self,
        collection_name: str,
        vector: list[float],
        limit: int=5
    ):

        return self.client.search(
            collection_name=collection_name,
            query_vector=vector,
            limit=limit
        )
