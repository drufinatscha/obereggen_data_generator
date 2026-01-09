class Column:
    def __init__(self, name, data_type, constraints=""):
        self.name = name
        self.data_type = data_type
        self.constraints = constraints

    def __str__(self):
        return f"{self.name} {self.data_type} {self.constraints}".strip()
