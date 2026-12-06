import re


def normalize_number_string(value):
    if not isinstance(value, str):
        return value
    s = value.replace(" ", "").strip()
    s = re.sub(r"^(rp\.?|@)+", "", s, flags=re.I)
    s = re.sub(r"x$", "", s, flags=re.I)
    if s == "":
        return None
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s):
        return s.replace(".", "").replace(",", ".")
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", s):
        return s.replace(",", "")
    if re.fullmatch(r"-?\d+,\d{1,2}", s):
        return s.replace(",", ".")
    return s
