from managers.configs.tasks_config_manager import TasksConfigManager
from managers.configs.registry_of_systems_config_manager import RegistryOfSystemsConfigManager
from managers.configs.system_scenarios_config_manager import SystemScenariosConfigManager



class ConfigManager:
    def __init__(self):
        self.systems = RegistryOfSystemsConfigManager()
        self.tasks = TasksConfigManager()
        self.scenarios = SystemScenariosConfigManager()
