from commands.abstract_class_commands import AbstractClassCommands, command, require_params



class SystemCommands(AbstractClassCommands):
    """
        Class with systems commands.
    """
    def __init__(self, log_manager=None):
        super().__init__()
        self.log_manager = log_manager
