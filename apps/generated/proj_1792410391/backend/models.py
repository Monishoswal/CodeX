from pydantic import BaseModel
class SaleRecord(BaseModel):
    id: int
    amount: float
    category: str
