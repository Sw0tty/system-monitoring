
import json
import asyncio
from uuid import UUID
from pathlib import Path
from typing import Generic, Type, TypeVar, Any

from models.base_models import BaseListConfigModel
from resources.app_consts import SYSTEMS_CONFIGS_DIR_PATH



T = TypeVar("T", bound=BaseListConfigModel)

class BaseConfigManager(Generic[T]):
    """
        An abstract class for inheritance in classes for working with json format config files located along a common path and containing lists of objects.
    """
    def __init__(self, config_path_from_base: Path, item_model: Type[T]):
        self.base_config_dir = SYSTEMS_CONFIGS_DIR_PATH
        self.config_path = self.base_config_dir / config_path_from_base
        self.item_model = item_model
        self._config_data: list[T] = []
        self._lock = asyncio.Lock()
        self._init_storage()

    @staticmethod
    def get_field_value(item: T, field: str) -> Any | None:
        """
            Return value of item by passed item's field.
        """
        return getattr(item, field, None)
    
    def _init_storage(self) -> None:
        """
            Init config file and loads in class param.
        """
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.config_path.exists():
            with self.config_path.open("w", encoding="utf-8") as file:
                json.dump([], file, indent=4, ensure_ascii=False)
        else:
            with self.config_path.open("r", encoding="utf-8") as file:
                raw_list = json.load(file)
            self._config_data = [self.item_model.model_validate(item) for item in raw_list]

    async def load_config(self) -> list[T]:
        """
            Loads data in class param from config file.
        """
        async with self._lock:
            with self.config_path.open("r", encoding="utf-8") as file:
                raw_list = json.load(file)
            self._config_data = [self.item_model.model_validate(item) for item in raw_list]
            return self.get_items()

    def _write_in_file(self) -> None:
        """
            Writes data to config file.
        """
        data_to_dump = [item.model_dump(mode="json") for item in self._config_data]
        temp_path = self.config_path.with_suffix(".tmp")
        with temp_path.open("w", encoding="utf-8") as f:
            json.dump(data_to_dump, f, indent=4, ensure_ascii=False)
        temp_path.replace(self.config_path)

    def get_items(self) -> list[T]:
        """
            Returns items from memory.
        """
        return list(self._config_data)
    
    def find_item_by_id(self, id: UUID) -> T | None:
        """
            Find item by passed id in memory.
        """
        return next((item for item in self._config_data if item.id == id), None)

    def filter_items(self, field: str, value: Any) -> list[T]:
        """
            Filter items by passed field and value in memory.
        """
        return [item for item in self._config_data if getattr(item, field, None) == value]

    async def add_item(self, item: T) -> None:
        """
            Add item and rewrites config file.
        """
        async with self._lock:
            self._config_data.append(item)
            self._write_in_file()

    async def delete_item(self, id: UUID) -> None:
        """
            Delete item and rewrites config file.
        """
        async with self._lock:
            self._config_data = [item for item in self._config_data if item.id != id]
            self._write_in_file()

    async def put_item(self, updated_item: T) -> None:
        """
            Put item and rewrites config file.
        """
        async with self._lock:
            for index, item in enumerate(self._config_data):
                if item.id == updated_item.id:
                    self._config_data[index] = updated_item
                    self._write_in_file()
                    break
