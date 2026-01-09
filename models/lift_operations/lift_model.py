class LiftModel:
    _id_counter = 1

    def __init__(self, lift_name, lift_type, ski_area, capacity_per_hour, duration_minutes, cost_per_ride):
        self.lift_id = LiftModel._id_counter
        LiftModel._id_counter += 1

        self.lift_name = lift_name
        self.lift_type = lift_type
        self.ski_area = ski_area
        self.capacity_per_hour = capacity_per_hour
        self.duration_minutes = duration_minutes
        self.cost_per_ride = cost_per_ride
