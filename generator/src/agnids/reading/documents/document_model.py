from pydantic import BaseModel, ConfigDict


class DocumentModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
