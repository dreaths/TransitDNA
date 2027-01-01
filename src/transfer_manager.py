
class TransferManager:

    def __init__(self, transfers):

        self.transfers = transfers

        self.transfer_rules = {}

        self.build_transfer_rules()

    def build_transfer_rules(self):

        for row in self.transfers.itertuples(index=False):

            from_stop = row.from_stop_id
            to_stop = row.to_stop_id

            transfer_type = int(row.transfer_type)

            if transfer_type == 2:

                minutes = float(row.min_transfer_time) / 60

                key = (from_stop, to_stop)

                self.transfer_rules[key] = minutes

    def get_min_transfer_time(self, from_stop, to_stop):
        key = (from_stop, to_stop)
        return self.transfer_rules.get(key, None)

    def calculate_transfer_time(self, from_stop, to_stop, walking_time):

        minimum_time = self.get_min_transfer_time(from_stop, to_stop)

        if minimum_time is None:
            return walking_time
        else:
            return max(minimum_time, walking_time)
