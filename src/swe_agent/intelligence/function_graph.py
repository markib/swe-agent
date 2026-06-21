class FunctionGraph:
    def __init__(self):
        self.calls = {}

    def add(self, function, calls):
        self.calls[function] = calls

    def dependencies(self, function):
        return self.calls.get(function, [])