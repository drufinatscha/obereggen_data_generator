class SchemaComponent:
    # this class should act as a blueprint for other classes
    def __init__(self, name, arguments):
        self.name = name
        self.table_name = name  # Alias for consistency
        self.arguments = arguments
        self.columns = arguments  # Alias for consistency

    def create_table_sql(self):
        # this works for every subclass
        # generate sql table statement for creating a table with its name and arguments
        # arguments can be a list of Column objects or a list of dicts
        columns = []
        for arg in self.arguments:
            if hasattr(arg, '__str__'):  # Column object
                columns.append(str(arg))
            else:  # dict format (for backward compatibility)
                column_def = f"{arg['name']} {arg['type']}"
                if 'constraints' in arg:
                    column_def += f" {arg['constraints']}"
                columns.append(column_def)
        columns_str = ", \n    ".join(columns)
        return f"CREATE TABLE {self.name} (\n    {columns_str}\n);"

    def _build_insert_from_dict(self, data_dict):
        """
        Takes a dictionary and matches it against defined columns.
        This demonstrates 'Defensive Programming' in OOP.
        """
        col_names = [col.name for col in self.columns]
        values = []

        for col in self.columns:
            val = data_dict.get(col.name)

            # Formatting logic based on data type
            if isinstance(val, str):
                values.append(f"'{val}'")
            elif isinstance(val, bool):
                values.append("TRUE" if val else "FALSE")
            else:
                values.append(str(val))

        return f"INSERT INTO {self.table_name} ({', '.join(col_names)}) VALUES ({', '.join(values)});"

    def generate_data(self):
        raise NotImplementedError(
            "Subclasses must implement generate_data method")
