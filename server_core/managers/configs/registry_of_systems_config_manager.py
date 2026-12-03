import os
import shutil
from uuid import UUID
from pathlib import Path
from typing import TypedDict, Unpack, TYPE_CHECKING

from models.system_models import SystemModel
from models.scenario_models import ScenarioModel
from managers.configs.base_config_manager import BaseConfigManager



if TYPE_CHECKING:
    from managers.configs.config_manager import ConfigManager


class ServicesKwargs(TypedDict, total=False):
    config_manager: ConfigManager

class SystemResource(SystemModel):
    scenarios: list[ScenarioModel]

class RegistryOfSystemsConfigManager(BaseConfigManager[SystemModel]):
    """
        Manager for working with registry_of_systems config file.
    """
    def __init__(self, config_path: Path = Path("registry_of_systems.json")):
        super().__init__(config_path, SystemModel)

    async def delete_item(self, id: UUID) -> None:
        await super().delete_item(id)
        system_dir = self.base_config_dir / str(id)
        if system_dir.exists() and system_dir.is_dir():
            shutil.rmtree(system_dir)

    async def add_item(self, item: SystemModel) -> None:
        await super().add_item(item)
        system_dir = self.base_config_dir / str(item.id)
        if not system_dir.exists():
            os.mkdir(system_dir)
            os.mkdir(system_dir / "screenshots")
            os.mkdir(system_dir / "cookies")

    async def get_item_resource(self, system: SystemModel, **kwargs: Unpack[ServicesKwargs]) -> SystemResource:
        config_manager: ConfigManager | None = kwargs.get("config_manager")
        if config_manager is not None:
            return SystemResource(
                **system.model_dump(),
                scenarios=(await config_manager.scenarios.get_items(system.id))
            )
        return SystemResource(**system.model_dump())

    async def get_items_resources(self, **kwargs) -> list[SystemResource]:
        result: list[SystemResource] = []
        for system in self._config_data:
            result.append(await self.get_item_resource(system, **kwargs))
        return result
    