class FactSkipassSalesModel:
    """Model representing a ski pass sale transaction with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, date_id: int, sales_channel_id: int, cash_desk_id: int,
                 skipass_type_id: int, customer_id: int, weather_condition_id: int,
                 total_revenue: float, discount_percentage: float, discount_amount: float,
                 price: float, tickets_sold: int) -> None:
        """
        Initialize a FactSkipassSales record.

        Args:
            date_id: Foreign key to dim_date
            sales_channel_id: Foreign key to dim_sales_channel
            cash_desk_id: Foreign key to dim_cash_desk
            skipass_type_id: Foreign key to dim_skipass_type
            customer_id: Foreign key to dim_customer
            weather_condition_id: Foreign key to dim_weather_condition
            total_revenue: Total revenue from sale
            discount_percentage: Discount percentage applied
            discount_amount: Discount amount in euros
            price: Base price before discount
            tickets_sold: Number of tickets sold
        """
        self.sale_id: int = FactSkipassSalesModel._id_counter
        FactSkipassSalesModel._id_counter += 1

        self.date_id: int = date_id
        self.sales_channel_id: int = sales_channel_id
        self.cash_desk_id: int = cash_desk_id
        self.skipass_type_id: int = skipass_type_id
        self.customer_id: int = customer_id
        self.weather_condition_id: int = weather_condition_id
        self.total_revenue: float = total_revenue
        self.discount_percentage: float = discount_percentage
        self.discount_amount: float = discount_amount
        self.price: float = price
        self.tickets_sold: int = tickets_sold
