from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker



# --- DB engine ---
DATABASE_URL = f"sqlite+aiosqlite:///./debug/systems_data.db"
db_engine = create_async_engine(DATABASE_URL)
async_session_maker = async_sessionmaker(
    bind=db_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)
