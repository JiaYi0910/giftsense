"""帳號、密碼與個人資料的格式檢查（前端 lib/config/account_rules.dart 有同樣的規則，畫面上會先擋下來）

後端再檢查一次，舊版 App 或直接呼叫 API 時也不能存入亂打的資料。
密碼「需同時有英文和數字」只在前端要求，後端只擋長度與空白，避免已註冊的舊帳號受影響。
每個函式回傳錯誤訊息；格式正確時回傳空字串。
"""
import re
from datetime import date, datetime

ACCOUNT_MAX = 100
NAME_MAX = 20
PASSWORD_MIN, PASSWORD_MAX = 8, 64

_EMAIL = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$")
_USER_ID = re.compile(r"^[A-Za-z][A-Za-z0-9_.\-]{3,19}$")
_NAME_SYMBOLS = set(" ·.-_'@")
_PHONE = re.compile(r"^09\d{8}$")


def account_error(account: str) -> str:
    account = (account or "").strip()
    if not account:
        return "請輸入帳號或 Email"
    if "@" in account:
        if len(account) > ACCOUNT_MAX or not _EMAIL.match(account):
            return "Email 格式不正確，例如 name@gmail.com"
        return ""
    if not _USER_ID.match(account):
        return "帳號需為 4～20 字、英文字母開頭，只能用英文、數字和 _ . -"
    return ""


def password_error(password: str) -> str:
    password = password or ""
    if not PASSWORD_MIN <= len(password) <= PASSWORD_MAX:
        return f"密碼需為 {PASSWORD_MIN}～{PASSWORD_MAX} 字"
    if any(ch.isspace() for ch in password):
        return "密碼不能有空白"
    return ""


def display_name_error(name: str, max_len: int = NAME_MAX) -> str:
    name = (name or "").strip()
    if not name:
        return "請輸入名稱"
    if len(name) > max_len:
        return f"名稱最多 {max_len} 字"
    if not all(ch.isalnum() or ch in _NAME_SYMBOLS for ch in name):
        return "名稱只能用中英文、數字和空白"
    if not any(ch.isalpha() for ch in name):
        return "名稱至少要有一個中文字或英文字母"
    return ""


def normalize_phone(phone: str) -> str:
    return re.sub(r"[\s\-]", "", phone or "")


def phone_error(phone: str) -> str:
    digits = normalize_phone(phone)
    if digits and not _PHONE.match(digits):
        return "手機號碼需為 09 開頭的 10 碼數字"
    return ""


def _parse_birthday(birthday: str):
    try:
        return datetime.strptime((birthday or "").strip().replace("-", "/"), "%Y/%m/%d").date()
    except ValueError:
        return None


def normalize_birthday(birthday: str) -> str:
    """1960-5-20、1960/05/20 都存成 1960/05/20；空白維持空白"""
    day = _parse_birthday(birthday)
    return day.strftime("%Y/%m/%d") if day else (birthday or "").strip()


def birthday_error(birthday: str) -> str:
    if not (birthday or "").strip():
        return ""
    day = _parse_birthday(birthday)
    if day is None:
        return "生日格式需為 YYYY/MM/DD，例如 1960/05/20"
    if day.year < 1900 or day > date.today():
        return "生日需在 1900 年之後、不能是未來的日期"
    return ""
