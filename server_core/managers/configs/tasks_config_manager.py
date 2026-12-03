from pathlib import Path

from models.task_models import TaskModel
from managers.configs.base_config_manager import BaseConfigManager



class TasksConfigManager(BaseConfigManager[TaskModel]):
    """
        Manager for working with tasks_templates config file.
    """
    def __init__(self, config_path: Path = Path("tasks_templates.json")):
        super().__init__(config_path, TaskModel)
