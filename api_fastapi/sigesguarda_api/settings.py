from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class MlFlow(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_prefix='MLFLOW_',
        env_file_encoding='utf-8',
        case_sensitive=False,
        extra='ignore',
    )

    db_user: str = Field(min_length=1)
    db_password: str = Field(min_length=1)
    db_name: str = Field(min_length=1)

    tracking_uri: str = Field(min_length=1)


class DataBase(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_prefix='SIGESGUARDA_DATABASE.',
        env_file_encoding='utf-8',
        case_sensitive=False,
        extra='ignore'
    )

    host: str = Field(min_length=1)
    port: str = Field(min_length=1)
    user: str = Field(min_length=1)
    password: str = Field(min_length=1)
    name: str = Field(min_length=1)
    ssl_mode: str = Field(min_length=1)


class APISigesguarda(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_prefix='API_SIGESGUARDA_',
        env_file_encoding='utf-8',
        case_sensitive=False,
        extra='ignore'
    )

    db_max_conns: int = Field(gt=0)
    db_min_conns: int = Field(ge=0)
    query_timeout: float = Field(gt=0)
    addr: str = Field(min_length=1)
    read_header_timeout: float = Field(gt=0)
    write_timeout: float = Field(gt=0)
    idle_timeout: float = Field(gt=0)
    shutdown_timeout: float = Field(gt=0)
