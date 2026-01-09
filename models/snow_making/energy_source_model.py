class EnergySourceModel:
    _id_counter = 1

    def __init__(self, energy_source_name, energy_type):
        self.energy_source_id = EnergySourceModel._id_counter
        EnergySourceModel._id_counter += 1

        self.energy_source_name = energy_source_name
        self.energy_type = energy_type
