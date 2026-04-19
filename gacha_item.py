import pydantic

class GachaItem(pydantic.BaseModel):
    rarity: int
    type: str
    is_up: bool = False
