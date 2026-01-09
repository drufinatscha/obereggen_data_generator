class SlopeModel:
    _id_counter = 1

    def __init__(self, slope_name, difficulty_level, length, ski_area):
        self.slope_id = SlopeModel._id_counter
        SlopeModel._id_counter += 1

        self.slope_name = slope_name
        self.difficulty_level = difficulty_level
        self.length = length
        self.ski_area = ski_area
