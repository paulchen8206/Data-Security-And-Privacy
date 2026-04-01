from typing import Any, Optional

from pyspark.sql.column import Column


def col(name: str) -> Column: ...

def lit(value: Any) -> Column: ...

def regexp_replace(
    string: Column | str,
    pattern: str,
    replacement: str,
) -> Column: ...

def sha2(col: Column | str, numBits: int) -> Column: ...

def to_date(col: Column | str, format: Optional[str] = ...) -> Column: ...
