class SalesChannelModel:
    _id_counter = 1

    def __init__(self, channel_name):
        self.channel_id = SalesChannelModel._id_counter
        SalesChannelModel._id_counter += 1

        self.channel_name = channel_name
