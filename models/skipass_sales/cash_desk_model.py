class CashDeskModel:
    _id_counter = 1

    def __init__(self, cash_desk_name, ski_area=None):
        self.cash_desk_id = CashDeskModel._id_counter
        CashDeskModel._id_counter += 1

        self.cash_desk_name = cash_desk_name
        self.ski_area = ski_area
