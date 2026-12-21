# ============================================================
# mini_pandas.py
# جایگزین سبک pandas برای استفاده در اندروید
# فقط API مورد نیاز: DataFrame, Series.iloc
# ============================================================


class Series:
    def __init__(self, data):
        self._data = list(data)

    @property
    def iloc(self):
        return self

    def __getitem__(self, index):
        return self._data[index]

    def __len__(self):
        return len(self._data)

    def __iter__(self):
        return iter(self._data)


class DataFrame:
    def __init__(self, data=None):
        self._columns = {}
        if data:
            for key, values in data.items():
                self._columns[key] = Series(values)

    def __getitem__(self, key):
        if key in self._columns:
            return self._columns[key]
        raise KeyError(f"Column '{key}' not found")

    def __len__(self):
        if not self._columns:
            return 0
        first = next(iter(self._columns.values()))
        return len(first)

    def __contains__(self, key):
        return key in self._columns


def read_excel(*args, **kwargs):
    raise NotImplementedError("Excel reading is disabled on Android")


def to_datetime(*args, **kwargs):
    from datetime import datetime
    return datetime.now()
# rebuild
