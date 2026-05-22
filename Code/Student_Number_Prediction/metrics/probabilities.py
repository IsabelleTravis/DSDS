from . import Metric, Column
from operator import and_, or_ 
from pandas import DataFrame, Series
import numpy as np
from pmis.tables.fact import agg_count, agg_rate, agg_sum
from pmis.abbr import *
import logging

class SNProbabilities(Metric):
    """ Metrics to create count columns for probability table to use for Student Number modelling"""

    def reg_col(condition:str)-> Column:
        return Column(
            aggregation=agg_sum,
            filters=lambda df: [(df[f'current_is_{condition}']!=0) & (df[SNP.HR]!=0)],
            apply_value=1
        )

    

    def weighted_probability_col(condition)-> Column:
        def weighted_rate(df, condition):

            year_order = {year:i +1 for i, year in enumerate(sorted(df[AY].unique().tolist()))}
            weights = df[AY].map(year_order)

            weighted_num = df[f'{condition}_registered'] * weights
            weighted_den = df[f'current_is_{condition}'] * weights

            return weighted_num/weighted_den if weighted_den != 0 else 0
        return Column(
            aggregation=agg_rate,
            post_agg_calculation=lambda df, c=condition : weighted_rate(df, condition)           
        )


    prob_enrol_den = Column(
        aggregation=agg_sum,
        col_name=SNP.W
    )
    prob_enrol_num = Column(
        aggregation=agg_sum,
        col_name=SNP.W,
        filters=lambda df: [df[SNP.HR]==1],
    )
    prob_enrol = Column(
        agg_rate, 
        post_agg_calculation=lambda df: df['prob_enrol_num']/df['prob_enrol_den']
    )
    

class IndividualisedProbability(Metric):

    prob_enrol = Column(agg_sum, col_name=SNP.PE)


class SNPredictions(Metric):
    """ Metrics to predict enrolments for SNP Analysis table """

    predicted_enrolment_applied = Column(
        aggregation=agg_sum,
        col_name=SNP.PEA)

    predicted_enrolment_future = Column(
        aggregation=agg_sum,
        col_name=SNP.PEF)
  
    predicted_enrolment_total = Column(
        aggregation=agg_sum,
        col_name=SNP.PET)