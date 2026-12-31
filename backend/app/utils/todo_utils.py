import re
from pydantic import TypeAdapter, HttpUrl
from pydantic_core import PydanticCustomError

_http_url = TypeAdapter(HttpUrl)


def blank_to_none(value):
    return None if isinstance(value, str) and not value.strip() else value


def check_http_url(value: str) -> str:
    # javascript: 같은 주소가 저장되지 않게 막는다. 입력한 문자열은 바꾸지 않는다
    try:
        if not value.lower().startswith(("http://", "https://")):
            raise ValueError
        _http_url.validate_python(value)
    except ValueError:
        raise PydanticCustomError(
            "url_parsing",
            "http:// 또는 https://로 시작하는 올바른 주소를 입력해 주세요.",
        )
    return value


def check_date_format(value):
    if value is not None and not (
        isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)
    ):
        raise PydanticCustomError(
            "date_format", "날짜는 YYYY-MM-DD 형식으로 입력해 주세요."
        )
    return value
