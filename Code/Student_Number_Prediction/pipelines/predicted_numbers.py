# from .. import state_and_bio_prerequisites
from pmis import Config
from pmis.abbr import *
from pmis.etl.classes import Pipeline, Node
from pmis.etl.load.df import overwrite
from pmis.etl.transform.aggregation import (produce_aggregates, add_post_agg_calculations)
from pmis.tables.fact.predictions import PredictedNumbers
from pmis.etl.transform.unique_col import add_unique_id_col
from pmis.etl.extract.student_number_predictions.daily_prediction import daily_prediction_instance
from pmis.metrics.predictions import Predictions

def pipeline(config:Config) -> Pipeline:
    """Pipeline to get a daily prediction of student numbers for the next academic year."""

    
    p:Pipeline = Pipeline(name = 'predicted-numbers')    

    p.add(
        Node(daily_prediction_instance),
        Node(Predictions.add_to_dataframe),
        Node(produce_aggregates, table=PredictedNumbers),
        Node(add_post_agg_calculations, table=PredictedNumbers),
        Node(overwrite, obj=PredictedNumbers, filter_fields=[AY]),
        add_to_last_added=True
    )
    return p



