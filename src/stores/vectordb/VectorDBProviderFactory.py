from .providers import QdrantDBProvider
from .VectorDBEnums import VectorDBEnums
from helpers.config import Settings
from controllers.BaseController import BaseController


class VectorDBProviderFactory:

    def __init__(self, app_settings: Settings):

        self.app_settings = app_settings
        self.base_controller = BaseController()

    def create(self, provider: str):
        if provider == VectorDBEnums.QDRANT.value:
            db_path = self.base_controller.get_database_path(db_name=self.app_settings.VECTOR_DB_PATH)
            return QdrantDBProvider(
                db_path=db_path,
                distance_method=self.app_settings.VECTOR_DB_DISTANCE_METHOD
            )

        return None
