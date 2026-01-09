class FactLiftOperationsModel():
    _lift_operation_id_counter = 1

    def __init__(self, date_id, lift_id, weather_id, slope_id, segment_id, total_duration_minutes, utilization_percentage):

        self.lift_operation_id = FactLiftOperationsModel._lift_operation_id_counter
        FactLiftOperationsModel._lift_operation_id_counter += 1

        self.date_id = date_id
        self.lift_id = lift_id
        self.weather_id = weather_id
        self.slope_id = slope_id
        self.segment_id = segment_id
        self.total_duration_minutes = total_duration_minutes
        self.utilization_percentage = utilization_percentage
