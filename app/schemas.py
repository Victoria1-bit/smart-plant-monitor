from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)


class SettingBase(BaseModel):
    min_temperature: int
    max_temperature: int


class SettingUpdate(SettingBase):
    min_temperature: int = Field(ge=0, le=30)
    max_temperature: int = Field(ge=10, le=45)


class SettingResponse(SettingBase):
    model_config = ConfigDict(from_attributes=True)


class ReadingResponse(BaseModel):
    # The format the pages expect (made by reading_to_dict)
    time: str
    timestamp: str
    device: str
    soil: str
    temperature: float | None
    temperature_status: str
    humidity: float | None
    light: str | None
    led: str
    simulated: bool


class StatusResponse(BaseModel):
    reading: ReadingResponse | None
    sensor_connected: bool
    settings: SettingResponse


class MessageResponse(BaseModel):
    message: str


class ReadingMessage(BaseModel):
    # A reading the Pi sends over MQTT.
    # Extra fields are refused, so nothing unexpected is saved.
    model_config = ConfigDict(extra="forbid")

    device: str = Field(pattern=r"^[A-Za-z0-9_-]{1,32}$")
    soil: str = Field(pattern=r"^(dry|wet)$")
    temperature: float | None = Field(default=None, ge=-20, le=60)
    humidity: float | None = Field(default=None, ge=0, le=100)
    light: str | None = Field(default=None, pattern=r"^(light|dark)$")
    led: str | None = Field(default=None, pattern=r"^(on|off)$")
    time: str | None = Field(default=None, max_length=40)
