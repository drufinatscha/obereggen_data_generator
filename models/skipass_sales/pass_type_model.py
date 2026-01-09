class PassTypeModel:
    _id_counter = 1

    def __init__(self, pass_name, duration_days, category):
        self.pass_type_id = PassTypeModel._id_counter
        PassTypeModel._id_counter += 1

        self.pass_name = pass_name
        self.duration_days = duration_days
        self.category = category
