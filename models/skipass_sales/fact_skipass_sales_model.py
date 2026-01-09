class FactSkipassSalesModel:
    _id_counter = 1

    def __init__(self, date_id, sales_channel_id, cash_desk_id, skipass_type_id, customer_id, weather_condition_id, total_revenue, discount_percentage, discount_amount, price, tickets_sold):
        self.sale_id = FactSkipassSalesModel._id_counter
        FactSkipassSalesModel._id_counter += 1

        self.date_id = date_id
        self.sales_channel_id = sales_channel_id
        self.cash_desk_id = cash_desk_id
        self.skipass_type_id = skipass_type_id
        self.customer_id = customer_id
        self.weather_condition_id = weather_condition_id
        self.total_revenue = total_revenue
        self.discount_percentage = discount_percentage
        self.discount_amount = discount_amount
        self.price = price
        self.tickets_sold = tickets_sold
