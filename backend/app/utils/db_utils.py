from sqlalchemy import inspect


def row_to_dict(row) -> dict:
    # relationship을 제외한 컬럼만 꺼낸다
    return {key: getattr(row, key) for key in inspect(row).mapper.column_attrs.keys()}
