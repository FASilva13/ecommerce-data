import os
import re
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    project: str
    location: str
    raw_dataset: str
    analytics_dataset: str
    source_project: str
    source_dataset: str

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            project=read_setting("BQ_PROJECT", r"[a-z][a-z0-9-]{4,28}[a-z0-9]"),
            location=read_setting("BQ_LOCATION", r"[A-Za-z][A-Za-z0-9-]{0,62}"),
            raw_dataset=read_setting("BQ_RAW_DATASET", r"[A-Za-z0-9_]{1,1024}"),
            analytics_dataset=read_setting(
                "BQ_ANALYTICS_DATASET", r"[A-Za-z0-9_]{1,1024}"
            ),
            source_project=read_setting(
                "BQ_SOURCE_PROJECT",
                r"[a-z][a-z0-9-]{4,28}[a-z0-9]",
                "bigquery-public-data",
            ),
            source_dataset=read_setting(
                "BQ_SOURCE_DATASET", r"[A-Za-z0-9_]{1,1024}", "thelook_ecommerce"
            ),
        )

    @property
    def raw_orders(self) -> str:
        return f"{self.project}.{self.raw_dataset}.orders"

    @property
    def fact_order_items(self) -> str:
        return f"{self.project}.{self.analytics_dataset}.fct_order_items"

    def source(self, table) -> str:
        return f"{self.source_project}.{self.source_dataset}.{table}"


def read_setting(name, pattern, default="") -> str:
    value = os.environ.get(name, default).strip()
    if re.fullmatch(pattern, value) is None:
        raise ValueError(f"Variável ausente ou inválida: {name}")
    return value
