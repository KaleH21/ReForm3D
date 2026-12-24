from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class ContractModel(BaseModel):
    """Gốc của mọi kiểu đi qua HTTP hoặc tiến trình: JSON camelCase, từ chối trường lạ."""

    model_config = ConfigDict(
        alias_generator=to_camel, populate_by_name=True, extra="forbid", frozen=True
    )
