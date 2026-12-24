import pandas as pd
from statsmodels.tsa.arima.model import ARIMA


class ForecastQueries:

    def weekly_forecast(self, periods=4, order=(1, 1, 1), drop_partial_week=True):
        """
        Forecast total weekly counts with ARIMA.
        :return df: history + forecast rows with Week label, value, lower/upper bounds
        """

        df = self.history_table.copy()
        ts = df['time_stamp'].dt.normalize()
        df['week_start'] = ts - pd.to_timedelta(ts.dt.weekday, unit='D')

        series = df.groupby('week_start').size()
        series = series.asfreq('W-MON', fill_value=0)

        if drop_partial_week and ts.max() < series.index[-1] + pd.Timedelta(days=6):
            series = series.iloc[:-1]

        fit = ARIMA(series, order=order).fit()
        fc = fit.get_forecast(steps=periods)
        pred = fc.predicted_mean.clip(lower=0)
        ci = fc.conf_int().clip(lower=0)

        def label(starts):
            return starts.astype(str) + ' - ' + (starts + pd.Timedelta(days=6)).astype(str)

        history = pd.DataFrame({
            'Week': label(series.index), 'Count': series.values, 'Type': 'Actual',
            'Lower': None, 'Upper': None,
        })
        forecast = pd.DataFrame({
            'Week': label(pred.index), 'Count': pred.values, 'Type': 'Forecast',
            'Lower': ci.iloc[:, 0].values, 'Upper': ci.iloc[:, 1].values,
        })

        return pd.concat([history, forecast], ignore_index=True)
