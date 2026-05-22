from pmis.metrics import Metric, Column
from pandas import DataFrame, Series 
from pmis.tables.fact import agg_sum, agg_rate
from pmis.abbr import *


def make_pred_cols(*n_instances:list[int]) -> dict:
    """Make columns for summing enrolments from the pred inst."""
    # the metrics column attributes
    attributes = {}
    for n in n_instances:
        def name(label, num=n):
            """Convenience function for naming columns."""
            return f'enrols_{num}_point_{label}'
        def filter(df:DataFrame, rows=n) -> list[Series]:
            instances = (
                df.instance_id.drop_duplicates() 
                .sort_values(ascending=False) 
                .iloc[:rows].values.tolist()
            )
            assert len(instances) <= rows
            return [df.instance_id.isin(instances)]
        attributes[name('sum')] = Column(
            aggregation=agg_sum,
            col_name=SNP.PET, 
            filters=filter,
            comment=f'Total enrols over last {n} instances'
        )
        def custom_mean(df, rows=n):
            return df[name('sum', num=rows)]/rows
        attributes[name('mean')] = Column(
            aggregation=agg_rate,
            post_agg_calculation=custom_mean
        )
    return attributes

Predictions = type('Predictions', (Metric,), make_pred_cols(1, 3, 5, 10))

