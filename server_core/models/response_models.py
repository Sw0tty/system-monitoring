from pydantic import BaseModel



class ResponseModel(BaseModel):
    ok: bool
    error_message: str | None = None
