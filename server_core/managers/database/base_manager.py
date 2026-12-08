from uuid import UUID
from abc import ABC, abstractmethod
from sqlmodel import SQLModel, select
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import Any, TYPE_CHECKING, Type, Sequence


if TYPE_CHECKING:
    from dependencies import DBManagerDep



class BaseManager[ModelType: SQLModel, ResourceModelType](ABC):
    def __init__(self, model: Type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session

    async def get(self, item_id: UUID) -> ModelType | None:
        """
            Returns item by id.
        """
        return await self.session.get(self.model, item_id)

    @abstractmethod
    async def get_item_resource(self, item: ModelType, dbm: DBManagerDep) -> ResourceModelType:
        """
            Override this method.
        """
        raise NotImplementedError

    async def get_items_resources(self, items: Sequence[ModelType], dbm: DBManagerDep) -> list[ResourceModelType]:
        """
            Returns items as resources.
        """
        result: list[ResourceModelType] = []
        for item in items:
            result.append(await self.get_item_resource(item, dbm))
        return result

    async def get_resources(self, dbm: DBManagerDep) -> list[ResourceModelType]:
        """
            Returns item and repairs in resources.
        """
        result: list[ResourceModelType] = []
        for item in (await self.get_all()):
            result.append(await self.get_item_resource(item, dbm))
        return result
    
    async def get_all_where_equal(self, column: str, value: Any) -> Sequence[ModelType]:
        """
            Returns items by equal statement.
        """
        if not hasattr(self.model, column):
            raise ValueError(f"Model {self.model.__name__} has no column '{column}'")
        model_column = getattr(self.model, column)
        statement = select(self.model).where(model_column == value)
        result = await self.session.exec(statement)
        return result.all()
    
    async def get_all(self, limit: int | None = None) -> Sequence[ModelType]:
        """
            Returns items.
        """
        if limit is not None:
            statement = select(self.model).limit(limit)
        else:
            statement = select(self.model)
        result = await self.session.exec(statement)
        return result.all()

    async def create(self, schema_in: SQLModel) -> ModelType:
        """
            Creates new item.
        """
        data = schema_in.model_dump(mode="json")
        db_obj = self.model.model_validate(data)
        self.session.add(db_obj)
        await self.session.commit()
        await self.session.refresh(db_obj)
        return db_obj

    async def update(self, existing_obj: ModelType, schema_in: SQLModel | dict[str, Any]) -> ModelType:
        """
            Updates the passed element and its new data.
        """
        if isinstance(schema_in, dict):
            update_data = dict(schema_in)
        else:
            update_data = schema_in.model_dump(exclude_unset=True, exclude={"id"})
        existing_obj.sqlmodel_update(update_data)
        self.session.add(existing_obj)
        await self.session.commit()
        await self.session.refresh(existing_obj)
        return existing_obj

    async def delete(self, item_id: UUID) -> bool:
        """
            Deletes item by id.
        """
        existing_obj = await self.get(item_id)
        if not existing_obj:
            return False
        await self.session.delete(existing_obj)
        await self.session.commit()
        return True
