import csv
import io
import re
import time
import urllib.error
import urllib.request

from django.conf import settings

_CACHE = {"at": 0, "student": None, "teacher": None, "error": None}

PRIVATE_SHEET_MSG = (
    "Could not read the student or teacher list. Share both Google Sheets as "
    "Anyone with the link can view."
)

REG_ALIASES = (
    "registrationnumber",
    "registrationno",
    "regno",
    "regnumber",
    "rollno",
    "rollnumber",
    "employeeid",
    "staffid",
    "empid",
    "employeeno",
    "staffno",
    "idno",
)
NAME_ALIASES = (
    "name",
    "fullname",
    "studentname",
    "teachername",
    "employeename",
)
EMAIL_ALIASES = ("email", "emailaddress", "mail", "e-mail")


def normalize_reg(value):
    return re.sub(r"\s+", "", str(value or "").strip()).upper()


def _norm_header(value):
    return re.sub(r"[^a-z0-9]+", "", str(value or "").lower())


def _cell(row, aliases, contains=None):
    mapped = {_norm_header(key): str(val or "").strip() for key, val in row.items()}
    for alias in aliases:
        val = mapped.get(alias)
        if val:
            return val
    if contains:
        for header, val in mapped.items():
            if val and all(token in header for token in contains):
                return val
    return ""


def _parse_csv(text):
    if not text or text.lstrip().startswith("<"):
        raise ValueError(PRIVATE_SHEET_MSG)
    reader = csv.DictReader(io.StringIO(text))
    return [row for row in reader if any(str(v or "").strip() for v in row.values())]


def _fetch_csv(sheet_id):
    url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid=0"
    req = urllib.request.Request(url, headers={"User-Agent": "ARS-Assignify/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            raise ValueError(PRIVATE_SHEET_MSG) from exc
        raise ValueError(f"Could not load the Google Sheet ({exc.code}).") from exc
    except urllib.error.URLError as exc:
        raise ValueError("Could not reach Google Sheets. Try again in a moment.") from exc
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    return _parse_csv(text)


def _row_record(row, role):
    reg = _cell(row, REG_ALIASES, contains=("reg",)) or _cell(
        row, (), contains=("roll",)
    ) or _cell(row, (), contains=("employee", "id"))
    name = _cell(row, NAME_ALIASES)
    if not name:
        first = _cell(row, ("firstname", "first"), contains=("first",))
        last = _cell(row, ("lastname", "last", "surname"), contains=("last",))
        name = " ".join(part for part in (first, last) if part)
    email = _cell(row, EMAIL_ALIASES)
    if not reg or not name or not email or "@" not in email:
        return None
    return {
        "registration_number": normalize_reg(reg),
        "name": name,
        "email": email.strip().lower(),
        "role": role,
    }


def _load_sheets(force=False):
    now = time.time()
    ttl = getattr(settings, "SHEET_CACHE_SECONDS", 300)
    if (
        not force
        and _CACHE["at"]
        and now - _CACHE["at"] < ttl
        and _CACHE["student"] is not None
        and _CACHE["teacher"] is not None
    ):
        return _CACHE["student"], _CACHE["teacher"]

    student_id = settings.STUDENT_SHEET_ID
    teacher_id = settings.TEACHER_SHEET_ID
    student_rows = _fetch_csv(student_id)
    teacher_rows = _fetch_csv(teacher_id)
    _CACHE["student"] = student_rows
    _CACHE["teacher"] = teacher_rows
    _CACHE["at"] = now
    _CACHE["error"] = None
    return student_rows, teacher_rows


def clear_cache():
    _CACHE.update({"at": 0, "student": None, "teacher": None, "error": None})


def lookup_registration(registration_number):
    """Return (record_dict, error_message). record is None when not found."""
    key = normalize_reg(registration_number)
    if not key:
        return None, "Enter a registration number."
    try:
        student_rows, teacher_rows = _load_sheets()
    except ValueError as exc:
        return None, str(exc)

    for row in student_rows:
        record = _row_record(row, "student")
        if record and record["registration_number"] == key:
            return record, None
    for row in teacher_rows:
        record = _row_record(row, "teacher")
        if record and record["registration_number"] == key:
            return record, None
    return None, None
