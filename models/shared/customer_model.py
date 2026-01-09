class CustomerModel:
    _id_counter = 1

    def __init__(self, segment_id, first_name, last_name, birth_date, customer_type, country_of_origin=None):
        self.customer_id = CustomerModel._id_counter
        CustomerModel._id_counter += 1

        self.segment_id = segment_id
        self.first_name = first_name
        self.last_name = last_name
        self.birth_date = birth_date
        self.customer_type = customer_type
        self.country_of_origin = country_of_origin
