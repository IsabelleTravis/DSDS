from .. import state_and_bio_prerequisites
from pmis import Config
from pmis.abbr import *
from pmis.etl.classes import Pipeline, Node
from pmis.etl.load.df import overwrite
from pmis.etl.extract.halo.id_map import get_applicant_id_map
from pmis.etl.extract.student.bio import add_bio
from pmis.etl.extract.student.dates import add_date_left_and_diff, add_student_dates
from pmis.etl.extract.student.fee_status import add_fee_status
from pmis.etl.extract.student.history_agg import add_stage_history
from pmis.etl.extract.student.time_series import get_time_series, track_individual, add_derivatives
from pmis.etl.extract.student.time_series.relevant_metrics import add_relevant_metric
from pmis.etl.load.df import overwrite
from pmis.etl.pipelines import state_and_bio_prerequisites
from pmis.etl.transform.aggregation import produce_aggregates, add_post_agg_calculations
from pmis.etl.transform.early_lookup import add_detail, add_course_lookups, add_fee_lookups
from pmis.etl.transform.temporal import add_date_normal
from pmis.etl.transform.unique_col import add_unique_id_col
from pmis.etl.transform.aggregation import (produce_aggregates, add_post_agg_calculations)
from pmis.etl.transform.early_lookup import add_course_lookups
from pmis.tables.dim import subject, student
from pmis.tables.fact.predictions import ProbabilityEnrolment
from pmis.etl.extract.student_number_predictions.get_data import get_data

from pmis.metrics.probabilities import SNProbabilities
from pmis.metrics.time_series import TimeSeriesCurrency
from pmis.etl.transform.cleaning import fill_empty_with_none, fill_empty_with_defaults
from pmis.etl.transform.student_number_predictions.transform_probability import (
    add_acad_year_weighting, add_month_of_application, fix_use_of_acad_year
)

def pipeline(config:Config) -> Pipeline:
    """Pipeline for SNP model probabilities"""

    
    p:Pipeline = state_and_bio_prerequisites(config)

    p.add(
        Node(get_applicant_id_map),
        Node(get_time_series),
        Node(track_individual),
        Node(add_derivatives),
        Node(add_unique_id_col),
        Node(add_stage_history),
        Node(add_date_normal),
        Node(add_fee_status),
        Node(add_fee_lookups),
        Node(add_course_lookups),
        Node(add_acad_year_weighting),
        Node(add_month_of_application),
        Node(fix_use_of_acad_year),
        Node(TimeSeriesCurrency.add_to_dataframe),
        Node(SNProbabilities.add_to_dataframe),
        Node(produce_aggregates, table=ProbabilityEnrolment),
        Node(add_post_agg_calculations, table=ProbabilityEnrolment),
        Node(overwrite, obj=ProbabilityEnrolment, filter_fields=[AY]),
        add_to_last_added=True
    )
    return p



