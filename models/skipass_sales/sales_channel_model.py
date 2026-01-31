class SalesChannelModel:
    """Model representing a sales channel with auto-incrementing ID."""

    _id_counter: int = 1

    def __init__(self, channel_name: str) -> None:
        """
        Initialize a SalesChannel.

        Args:
            channel_name: Name of the sales channel
        """
        if not channel_name or not channel_name.strip():
            raise ValueError("Channel name cannot be empty")

        self.sales_channel_id: int = SalesChannelModel._id_counter
        SalesChannelModel._id_counter += 1

        self.channel_name: str = channel_name.strip()
