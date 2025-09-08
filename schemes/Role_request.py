
from pydantic import BaseModel
class RoleRequest(BaseModel):
    requested_role: str
