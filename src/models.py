from pydantic import BaseModel, Field
from typing import List


class ContractChangeOutput(BaseModel):
    sections_changed: List[str] = Field(
        description="Identificadores de las secciones modificadas en el contrato"
    )
    topics_touched: List[str] = Field(
        description="Categorías legales o comerciales afectadas por los cambios"
    )
    summary_of_the_change: str = Field(
        description="Descripción detallada de todos los cambios introducidos por la adenda"
    )