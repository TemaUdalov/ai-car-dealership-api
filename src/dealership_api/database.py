from dealership_api.config import settings
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from psycopg.conninfo import make_conninfo

async_engine = create_async_engine(
    settings.database_url,
    echo=True,
    hide_parameters=True
)

async_session_factory = async_sessionmaker(
    bind=async_engine,
    expire_on_commit=False
)

def get_checkpoint_dsn() -> str:
    url = settings.database_url

    return make_conninfo(
        host=url.host,
        port=url.port,
        dbname=url.database,
        user=url.username,
        password=url.password
    )
