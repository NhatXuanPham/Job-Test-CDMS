import io
import json
from zipfile import BadZipFile

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException
from pydantic import ValidationError

from exceptions import InvalidFileError
from schemas.product import ProductSchema
from utils.helpers import to_int, to_bool, to_list

STR_FIELDS = ("sku", "partnerSKU", "productName", "assetType", "color", "size", "description")


def parse_excel(file_bytes: bytes, filename: str | None = None) -> tuple[list[ProductSchema], list[dict]]:
    if filename is not None and not filename.lower().endswith(".xlsx"):
        raise InvalidFileError("Only .xlsx files are supported")

    try:
        wb = load_workbook(io.BytesIO(file_bytes), read_only=True, data_only=True)
    except (BadZipFile, InvalidFileException) as exc:
        raise InvalidFileError("Invalid or corrupted .xlsx file") from exc

    ws = wb.active

    rows = list(ws.iter_rows(values_only=True))
    wb.close()

    if not rows:
        return [], []

    headers = [str(col).strip() if col is not None else "" for col in rows[0]]
    items: list[ProductSchema] = []
    errors: list[dict] = []

    for row_index, values in enumerate(rows[1:], start=2):
        if all(v is None or str(v).strip() == "" for v in values):
            continue

        raw = dict(zip(headers, values))

        for field in STR_FIELDS:
            if field in raw and raw[field] is not None:
                raw[field] = str(raw[field])

        try:
            raw["productId"] = to_int(raw.get("productId"))
            raw["hasSerial"] = to_bool(raw.get("hasSerial"))
            raw["hasExpiration"] = to_bool(raw.get("hasExpiration"))
            raw["isActive"] = to_bool(raw.get("isActive"))
            raw["units"] = to_list(raw.get("units"))
            raw["categories"] = to_list(raw.get("categories"))
            items.append(ProductSchema(**raw))
        except (ValidationError, json.JSONDecodeError, ValueError) as exc:
            errors.append({"row": row_index, "error": str(exc)})

    return items, errors