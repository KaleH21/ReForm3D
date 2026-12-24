from typing import Literal

from reform.contracts.base import ContractModel


class Health(ContractModel):
    status: Literal["ok"]
    version: str
