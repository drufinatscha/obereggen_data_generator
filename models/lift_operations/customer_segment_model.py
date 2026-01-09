class CustomerSegmentModel:
    _id_counter = 1

    def __init__(self, pass_category, age_group):
        self.segment_id = CustomerSegmentModel._id_counter
        CustomerSegmentModel._id_counter += 1

        self.pass_category = pass_category
        self.age_group = age_group
