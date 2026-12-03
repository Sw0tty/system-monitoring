import inspect
from functools import wraps
from typing import Callable, Any
from pydantic import BaseModel, Field
from playwright.async_api import Page, BrowserContext



class CommandBackend(BaseModel):
    label: str
    func: Callable[[Page, BrowserContext, dict[str, Any]], Any] = Field(exclude=True)


class CommandFrontend(BaseModel):
    label: str
    value: str


def command(code: str, label: str):
    def decorator(func):
        func._command_meta = (code, label)
        return func
    return decorator


def require_params(*required_keys: str):
    def decorator(func):
        @wraps(func)
        async def wrapper(self, page: Page, context: BrowserContext, params: dict, *args, **kwargs):
            missing = [key for key in required_keys if key not in params or params[key] is None]
            if missing:
                raise ValueError(
                    f"Ошибка в команде '{func.__name__}': отсутствуют обязательные параметры: {', '.join(missing)}"
                )
            return await func(self, page, context, params, *args, **kwargs)
        return wrapper
    return decorator


class AbstractClassCommands:
    """
        An abstract class for inheritance to command description classes 
    """
    def __init__(self):
        self._commands: dict[str, CommandBackend] = {}
        
        for attr_name in dir(self):
            attr = getattr(self, attr_name)
            meta = getattr(attr, "_command_meta", None)
            if callable(attr) and meta is not None:
                code, label = meta
                self._commands[code] = CommandBackend(label=label, func=attr)

    def get_command(self, code: str) -> CommandBackend | None:
        """
            Returns command from dict by passed code or None.
        """
        return self._commands.get(code, None)

    def commands_list_for_frontend(self) -> list[CommandFrontend]:
        """
            Returns commands list form frontend select element.
        """
        return [CommandFrontend(label=value.label, value=key) for key, value in self._commands.items()]
    