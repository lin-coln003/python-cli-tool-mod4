
class Person:
    def __init__(self, name):
        self._name = self._validate_name(name)

    @staticmethod
    def _validate_name(name):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Name cannot be empty.")
        return name.strip()

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = self._validate_name(value)

    def __str__(self):
        return self.name
