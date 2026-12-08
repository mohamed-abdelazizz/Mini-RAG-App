from .providers import OpenAIProvider, CoHereProvider
from .LLMEnums import LLMEnums
from helpers.config import Settings


class LLMProviderFactory:

    def __init__(self, app_settings: Settings):

        self.app_settings = app_settings

    def create(self, provider: str):

        if provider == LLMEnums.OPENAI.value:
            return OpenAIProvider(
                api_key=self.app_settings.OPENAI_API_KEY,
                api_url=self.app_settings.OPENAI_API_URL,
                default_input_max_characters=self.app_settings.INPUT_DEFAULT_MAX_CHARACTERS,
                default_generation_max_output_tokens=self.app_settings.GENERATION_DEFAULT_MAX_TOKENS,
                default_generation_temperature=self.app_settings.GENERATION_DEFAULT_TEMPERATURE
            )

        if provider == LLMEnums.COHERE.value:
            return CoHereProvider(
                api_key=self.app_settings.COHERE_API_KEY,
                default_input_max_characters=self.app_settings.INPUT_DEFAULT_MAX_CHARACTERS,
                default_generation_max_output_tokens=self.app_settings.GENERATION_DEFAULT_MAX_TOKENS,
                default_generation_temperature=self.app_settings.GENERATION_DEFAULT_TEMPERATURE
            )

        return None
