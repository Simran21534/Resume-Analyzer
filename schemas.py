from pydantic import BaseModel
from typing import Optional


class ResumeData(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    education: list[str] = []
    skills: list[str] = []
    experience: list[str] = []
    projects: list[str] = []