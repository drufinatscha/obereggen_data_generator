class WaterSourceModel:
    _id_counter = 1

    def __init__(self, water_source_name):
        self.water_source_id = WaterSourceModel._id_counter
        WaterSourceModel._id_counter += 1

        self.water_source_name = water_source_name
