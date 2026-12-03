from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class UserOut(BaseModel):
    id: str
    email: str
    name: str


class AuthResponse(BaseModel):
    token: str
    user: UserOut


class RegisterIn(BaseModel):
    email: str
    name: str = ""
    password: str = Field(min_length=6)


class LoginIn(BaseModel):
    email: str
    password: str


class ProjectCreateIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    module: Optional[str] = None
    brief: str = ""


class ProjectOut(BaseModel):
    id: str
    name: str
    module: str
    brief: str
    client_name: str = ""
    maturity_score: float = 0.0
    blocks: List[Dict[str, Any]] = []
    answers: Dict[str, Any] = {}
    alerts: List[Dict[str, Any]] = []
    share_token: Optional[str] = None
    share_mode: Optional[str] = None


class AnswerIn(BaseModel):
    qid: str
    value: Any


class GenerateOut(BaseModel):
    blocks: List[Dict[str, Any]]


class ShareOut(BaseModel):
    token: str
    share_url: str


class CommentIn(BaseModel):
    block_id: str
    text: str = Field(min_length=1, max_length=2000)
    author: str = "Anonyme"
