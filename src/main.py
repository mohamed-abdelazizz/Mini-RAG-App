from fastapi import FastAPI
from routes import base, data
from motor.motor_asyncio import AsyncIOMotorClient
from helpers.config import get_settings
from stores.llm.LLMProviderFactory import LLMProviderFactory
from stores.vectordb.VectorDBProviderFactory import VectorDBProviderFactory

app = FastAPI()


async def startup_span():
    app_settings = get_settings()
    app.mongo_connection = AsyncIOMotorClient(app_settings.MONGODB_URL)
    app.db_client = app.mongo_connection[app_settings.MONGODB_DATABASE]

    llm_provider_factory = LLMProviderFactory(app_settings=app_settings)
    vectordb_provider_factory = VectorDBProviderFactory(app_settings=app_settings)

    app.generation_client = llm_provider_factory.create(provider=app_settings.GENERATION_BACKEND)
    app.generation_client.set_generation_model(model_id=app_settings.GENERATION_MODEL_ID)

    app.embedding_client = llm_provider_factory.create(provider=app_settings.EMBEDDING_BACKEND)
    app.embedding_client.set_embedding_model(model_id=app_settings.EMBEDDING_MODEL_ID,
                                             embedding_size=app_settings.EMBEDDING_MODEL_SIZE)

    app.vectordb_client = vectordb_provider_factory.create(provider=app_settings.VECTOR_DB_BACKEND)
    app.vectordb_client.connect()

async def shutdown_span():
    app.mongo_connection.close()
    app.vectordb_client.disconnect()


app.router.on_startup.append(startup_span)
app.router.on_shutdown.append(shutdown_span)


app.include_router(base.base_router)
app.include_router(data.data_router)

