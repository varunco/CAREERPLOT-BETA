from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
 model_config=SettingsConfigDict(env_file='.env',extra='ignore')
 database_url:str='sqlite:///./preppilot.db'
 jwt_secret:str='development-only-change-this-secret-to-at-least-32-characters'
 access_token_minutes:int=30
 frontend_origin:str='http://localhost:5173'
 max_upload_mb:int=5
 upload_dir:str='private_uploads'

settings = Settings()
