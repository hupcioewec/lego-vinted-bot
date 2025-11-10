import re

SET_REGEX = re.compile(r"\b(\d{3,7})\b")
COMMON_BLACKLIST = set(["2020", "2021", "2022", "2023", "2024"])

def extract_set_numbers(text: str):
    if not text:
        return []
    found = SET_REGEX.findall(text)
    results = [f for f in set(found) if f not in COMMON_BLACKLIST]
    return results
