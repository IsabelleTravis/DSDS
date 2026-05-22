from datetime import datetime, timedelta
from itertools import count
from typing import NamedTuple
from operator import and_
import re
from pandas import DataFrame, Series
from sqlalchemy import Engine, select, func
from numpy import where, nan

from pmis.etl.extract import QueryReader
from pmis.etl.transform.temporal import normalize_datetime, date_to_acad_year
from pmis import Config 
from pmis.abbr import * 
from pmis.tables.fact.predictions import ProbabilityEnrolment as pe

def add_probabilities_to_ind_apps(
        df:DataFrame, 
        config:Config,
        engine_dw:Engine,    
        acad_year:int,
        symmetric_days_to_use_for_average:int=10,
        date_normal_to_use_for_getting_predictions:datetime=None,
    ) -> DataFrame:
    """
    
    Extracts probability of enrolment from data warehouse table and adds prediction to each application record. 

    Parameters
    ----------

    df:DataFrame
        DataFrame of individual applications
    config: Config
        PMIS configuration object
    engine_dw: Engine
        Engine to query data warehouse table of probability of enrolment aggregated by date, month of application and course.
    acad_year: int
        Academic year
    symmetric_days_to_use_for_average: int, default 10
        Number of days on either side of date to include in average
    date_normal_to_use_for_getting_predictions: datetime, default None
        Optional normalised date
    
    
    Returns
    -------

    DataFrame
        Dataframe of individual applications with column of predicted probability of enrolment. 

    """

    if (date_to_acad_year(datetime.now())+1)!=acad_year:
        df[SNP.PE] = nan
        return df
    df_p = _get_probabilities(
        engine_dw=engine_dw,    
        acad_year=acad_year,
        symmetric_days_to_use_for_average=symmetric_days_to_use_for_average,
        date_normal_to_use_for_getting_predictions=date_normal_to_use_for_getting_predictions,
    )
    df = _apply_probabilities(
        df=df,
        df_p=df_p,
        config=config,
        symmetric_days_to_use_for_average=symmetric_days_to_use_for_average,
    )
    return df 

def _get_probabilities(
        engine_dw:Engine,    
        acad_year:int,
        symmetric_days_to_use_for_average:int=10,
        date_normal_to_use_for_getting_predictions:datetime=None,
    ):

    """
    Internal function to calculate average probability of enrolment based of dw probability table.

    Parameters
    ----------
    engine_dw: Engine
        Engine to query data warehouse table of probability of enrolment aggregated by date, month of application and course.
    acad_year: int
        Academic year
    symmetric_days_to_use_for_average: int, default 10
        Number of days on either side of date to include in average
    date_normal_to_use_for_getting_predictions: datetime, default None
        Optional normalised date

    Returns
    -------

    DataFrame
        DataFrame of probabilities to be used in internal function _add_probabilities().
    
    """
    if date_normal_to_use_for_getting_predictions is None:
        dt_normal = normalize_datetime(datetime.now(), acad_year)
    else:
        # make sure the date looks roughly normal
        assert 1995<=date_normal_to_use_for_getting_predictions.year<2005
        dt_normal = date_normal_to_use_for_getting_predictions
    # establish dates of interest 
    min_date = dt_normal - timedelta(days=symmetric_days_to_use_for_average)
    max_date = dt_normal + timedelta(days=symmetric_days_to_use_for_average)
    
    query = select(
        pe.acad_year, 
        pe.month_application,
        pe.subj, 
        pe.grouped_by,
        pe.level,
        pe.current_state_code,
        func.sum(pe.prob_enrol_den).label(SNP.PED),
        func.avg(pe.prob_enrol).label(SNP.PE),
    ).where(
        pe.date_normal>=min_date,
        pe.date_normal<=max_date,
        pe.acad_year==acad_year
    ).group_by(
        pe.acad_year, 
        pe.month_application,
        pe.subj, 
        pe.grouped_by,
        pe.level,
        pe.current_state_code
    )

    df_p = QueryReader(engine_dw, query).read()
    return df_p


def _apply_probabilities(
        df:DataFrame,
        df_p:DataFrame,
        config:Config,
        symmetric_days_to_use_for_average:int=10,
    ):

    """
    Internal function to match application with probability of registering.

    Parameters
    ----------

    df: DataFrame
        DataFrame of individual applications
    
    df_p: DataFrame
        DataFrame of probabilities calculated by _get_probabilities
    
    config: Config
        PMIS configuration object
    
    symmetric_days_to_use_for_average: int, default 10
        Number of days on either side of date to include in average
    
    Returns
    -------

    DataFrame
        DataFrame of applications with probabilty of enrolment.    
    """
    # for enumerating group by clauses safely
    n = count()

    class GBInstance:
        """Convenience class to make group by clause generation cleaner
        and for easier ordering of clauses by preference."""
        def __init__(self, column_tuple):
            self.column_tuple:tuple[str,] = column_tuple
            self.value = next(n)

        @property
        def gb_clause(self) -> str:
            return ','.join(sorted(self.column_tuple))

        @property 
        def preference_number(self) -> int:
            self.value += len(self.column_tuple)*1000
            if SUBJ in self.column_tuple:
                self.value += 500
            return self.value 

    gb_instances:list[GBInstance] = [GBInstance(x) for x in pe.get_groups()]

    # need to alter 'new' stage codes, so make copy and set 'unseen' ones to application
    copy_of_csc = df[CSC].copy()
    existing_cscs = df_p[CSC].unique()
    missing_states = [c for c in df[CSC].unique() if c not in existing_cscs]
    df.loc[df[CSC].isin(missing_states), CSC] = 'is_application'

    df[SNP.M] = df[SNP.D_A].dt.strftime('%B')

    # join to each group by possibility
    for gb_instance in gb_instances:
        cols_to_join_on = [c for c in gb_instance.column_tuple if c not in [Dt.A, Dt.N]]
        gb_clause = gb_instance.gb_clause
        df_p_subset = df_p[df_p[GB]==gb_clause].copy()
        df_p_subset = df_p_subset.filter(cols_to_join_on+[SNP.PE, SNP.PED])
        df_p_subset = df_p_subset.rename(columns={
            SNP.PE: f'{SNP.PE}_{gb_clause}',
            SNP.PED: f'{SNP.PED}_{gb_clause}',
        })
        df = df.merge(
            df_p_subset, 
            how='left', 
            on=cols_to_join_on
        )
        # fill blanks 
        for col in [f'{SNP.PE}_{gb_clause}', f'{SNP.PED}_{gb_clause}']:
            df[col] = df[col].astype(float).fillna(0.0)
    
    # revert CSC to actual value 
    df[CSC] = copy_of_csc

    # at this point, there's a pair of columns for each group by clause. 

    # Arbitrarily small initial value 
    df[SNP.PE] = 0.01
    df[SNP.PEGB] = '[Arbitrary small number]'
    for gb_instance in sorted(gb_instances, key=lambda x: x.preference_number):
        # applying successively 'smaller' masks, looking at more specific group by combinations each time
        mask = and_(
            df[f'{SNP.PED}_{gb_instance.gb_clause}']>=(30*symmetric_days_to_use_for_average*2),
            df[f'{SNP.PE}_{gb_instance.gb_clause}']<1,
        )
        df.loc[mask, SNP.PE] = df.loc[mask, f'{SNP.PE}_{gb_instance.gb_clause}']
        df.loc[mask, SNP.PED] = df.loc[mask, f'{SNP.PED}_{gb_instance.gb_clause}']
        df.loc[mask, SNP.PEGB] = gb_instance.gb_clause

    # scale back the prob_enrol for applicants with total prob >= 1
    df_mod = df[[SID, SNP.PE]].groupby(SID).sum().reset_index()
    Q = 'quotient'
    df_mod[Q] = (df_mod[SNP.PE]*1.01).clip(lower=1)
    df = df.merge(
        df_mod[[SID, Q]], 'inner', on=SID
    )
    df[SNP.PE] /= df[Q]
    
    config.debug_df(df, 'with_probabilities')

    return df
