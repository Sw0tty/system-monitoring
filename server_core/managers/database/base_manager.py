from uuid import UUID
from sqlmodel import SQLModel, select
from datetime import datetime, timezone
from typing import Generic, TypeVar, Type, Sequence
from sqlmodel.ext.asyncio.session import AsyncSession



ModelType = TypeVar("ModelType", bound=SQLModel)

class BaseManager(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session

    async def get(self, item_id: UUID) -> ModelType | None:
        return await self.session.get(self.model, item_id)

    async def get_all(self, limit: int | None = None) -> Sequence[ModelType]:
        if limit is not None:
            statement = statement.limit(limit)
        else:
            statement = select(self.model)
        result = await self.session.exec(statement)
        return result.all()

    async def create(self, schema_in: SQLModel) -> ModelType:
        db_obj = self.model.model_validate(schema_in)
        self.session.add(db_obj)
        await self.session.commit()
        await self.session.refresh(db_obj)
        return db_obj

    async def update(self, db_obj: ModelType, schema_in: SQLModel) -> ModelType:
        update_data = schema_in.model_dump(exclude_unset=True)
        if hasattr(db_obj, "updated_at"):
            update_data["updated_at"] = datetime.now(timezone.utc)
        db_obj.sqlmodel_update(update_data)
        self.session.add(db_obj)
        await self.session.commit()
        await self.session.refresh(db_obj)
        return db_obj

    async def delete(self, item_id: UUID) -> bool:
        db_obj = await self.get(item_id)
        if not db_obj:
            return False
        await self.session.delete(db_obj)
        await self.session.commit()
        return True
