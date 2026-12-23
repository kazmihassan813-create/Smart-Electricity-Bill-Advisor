import calendar
import pandas as pd

class ConsumptionAnalyzer:

    def prepare_data(self, bills):
        if bills.empty:
            return bills

        data = bills.copy()

        data["billing_month"] = pd.to_datetime(
            data["billing_month"],
            format="%Y-%m"
        )

        data = data.sort_values("billing_month")

        data["days"] = data["billing_month"].apply(
            lambda date: calendar.monthrange(
                date.year, date.month
            )[1]
        )

        data["daily_average"] = data["units"] / data["days"]

        data["previous_units"] = data["units"].shift(1)

        data["unit_change"] = (
            data["units"] - data["previous_units"]
        )

        data["percentage_change"] = (
            data["unit_change"] / data["previous_units"] * 100
        )

        return data

    def get_highest_month(self, data):
        if data.empty:
            return None

        return data.loc[data["units"].idxmax()]

    def get_average_consumption(self, data):
        if data.empty:
            return 0

        return data["units"].mean()