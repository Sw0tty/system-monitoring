from pathlib import Path

from models.scenario_models import ScenarioModel
from managers.configs.stateless_base_system_config_manager import StatelessBaseSystemConfigManager



class SystemScenariosConfigManager(StatelessBaseSystemConfigManager[ScenarioModel]):
    """
        Manager for working with system scenarios config file.
    """
    def __init__(self, config_path: Path = Path("scenarios.json")):
        super().__init__(config_path, ScenarioModel)
