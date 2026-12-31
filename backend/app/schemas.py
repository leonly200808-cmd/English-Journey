from pydantic import BaseModel, ConfigDict, Field

class LoginInput(BaseModel):
    username: str = Field(min_length=1, max_length=32)
    password: str = Field(min_length=1, max_length=256)

class RegisterInput(BaseModel):
    username: str = Field(min_length=3, max_length=32, pattern=r"^[A-Za-z0-9_-]+$")
    password: str = Field(min_length=10, max_length=256)

class CreateUserInput(BaseModel):
    username: str = Field(min_length=3, max_length=32, pattern=r"^[A-Za-z0-9_-]+$")
    password: str = Field(min_length=10, max_length=256)
    role: str = Field(default="learner", pattern=r"^(learner|admin)$")

class ChangePasswordInput(BaseModel):
    current_password: str
    new_password: str = Field(min_length=10, max_length=256)

class UserOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    role: str
    is_active: bool
    gender: str = "unspecified"


class ChangeGenderInput(BaseModel):
    gender: str = Field(pattern=r"^(male|female|unspecified)$")


class AdminResetPasswordInput(BaseModel):
    new_password: str = Field(min_length=10, max_length=256)
