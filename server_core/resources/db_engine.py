from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from resources.app_consts import APP_DATA_DIR_PATH



# --- DB engine ---
# DATABASE_URL = f"sqlite+aiosqlite:///./debug/systems_data.db"
DATABASE_URL = f"sqlite+aiosqlite:///{APP_DATA_DIR_PATH}/systems_data.db"
db_engine = create_async_engine(DATABASE_URL)
async_session_maker = async_sessionmaker(
    bind=db_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)
