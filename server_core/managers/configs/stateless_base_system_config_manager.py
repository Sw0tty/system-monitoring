
import json
import asyncio
from uuid import UUID
from pathlib import Path
from typing import Generic, Type, TypeVar, Any

from models.base_models import BaseListConfigModel
from resources.app_consts import SYSTEMS_CONFIGS_DIR_PATH



T = TypeVar("T", bound=BaseListConfigModel)

class StatelessBaseSystemConfigManager(Generic[T]):
    """
        An abstract class for inheritance in classes for working with json format config files located along the personal path of each system and containing lists of objects.
    """
    def __init__(self, config_path_from_system_dir: Path, item_model: Type[T]):
        self.base_config_dir = SYSTEMS_CONFIGS_DIR_PATH
        self.config_path_from_system_dir = config_path_from_system_dir
        self.item_model = item_model
        self._lock = asyncio.Lock()

    @staticmethod
    def get_field_value(item: T, field: str) -> Any | None:
        return getattr(item, field, None)

    def get_config_path(self, system_id: UUID) -> Path:
        return self.base_config_dir / str(system_id) / self.config_path_from_system_dir

    async def get_items(self, system_id: UUID) -> list[T]:
        """
            Load and return items from file.
        """
        async with self._lock:
            config_path = self.get_config_path(system_id)
            if not config_path.exists():
                with config_path.open("w", encoding="utf-8") as file:
                    json.dump([], file, indent=4, ensure_ascii=False)
                return []
            with config_path.open("r", encoding="utf-8") as file:
                raw_list = json.load(file)
            return [self.item_model.model_validate(item) for item in raw_list]

    def _write_in_file(self, system_id: UUID, data: list[T]) -> None:
        """
            Writes data in config file.
        """
        data_to_dump = [item.model_dump(mode="json") for item in data]
        temp_path = self.get_config_path(system_id).with_suffix(".tmp")
        with temp_path.open("w", encoding="utf-8") as f:
            json.dump(data_to_dump, f, indent=4, ensure_ascii=False)
        temp_path.replace(self.get_config_path(system_id))
    
    async def find_item_by_id(self, system_id: UUID, item_id: UUID) -> T | None:
        return next((item for item in await self.get_items(system_id) if item.id == item_id), None)

    async def filter_items(self, system_id: UUID, field: str, value: Any) -> list[T]:
        return [item for item in await self.get_items(system_id) if getattr(item, field, None) == value]

    async def add_item(self, system_id: UUID, item: T) -> None:
        """
            Добавление объекта.
        """
        config_data = await self.get_items(system_id)
        async with self._lock:
            config_data.append(item)
            self._write_in_file(system_id, config_data)

    async def delete_item(self, system_id: UUID, id: UUID) -> None:
        """
            Удаление объекта.
        """
        async with self._lock:
            config_data = [item for item in await self.get_items(system_id) if item.id != id]
            self._write_in_file(system_id, config_data)

    async def put_item(self, system_id: UUID, updated_item: T) -> None:
        """
            Replace full data of object.
        """
        config_data = await self.get_items(system_id)
        async with self._lock:
            for index, item in enumerate(config_data):
                if item.id == updated_item.id:
                    config_data[index] = updated_item
                    self._write_in_file(system_id, config_data)
                    break
