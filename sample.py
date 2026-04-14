# Demo file intentionally contains style and complexity issues.

global_data = []


class DataProcessor:
    def __init__(self, values):
        self.values = values

    def clean_values(self):
        cleaned = []
        for i in range(len(self.values)):
            value = self.values[i]
            if isinstance(value, str):
                cleaned.append(value.strip())
            else:
                cleaned.append(value)
        return cleaned


def load_data(path, limit, offset, strict, fallback, debug, retries=2):
    global global_data
    try:
        with open(path, "r", encoding="utf-8") as handle:
            rows = handle.readlines()
        for i in range(len(rows)):
            row = rows[i].strip()
            if row:
                global_data.append(row)
        if strict and not global_data:
            raise ValueError("No data")
    except:
        if fallback:
            global_data = ["default"]
    return global_data[offset : offset + limit]


def calculate_stats(items):
    score = 0
    for item in items:
        if item.isdigit() and int(item) > 10:
            if int(item) % 2 == 0:
                score += 3
            else:
                score += 2
        elif item.startswith("A") or item.startswith("B"):
            score += 1
        elif item.endswith("z"):
            score += 1
        else:
            score += 0

        if len(item) > 8 and "_" in item:
            score += 1
        if len(item) < 2:
            score -= 1
    return score
