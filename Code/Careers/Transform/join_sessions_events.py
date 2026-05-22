from pandas import DataFrame
import logging
import pandas as pd
from pmis import Config
from pmis.etl.classes import Concatenator
from pmis.abbr import *
from pmis.etl.transform.cleaning import numeric_series_to_string
from pmis.helpers import MonthMap
from pmis.etl.extract.target_connect.get_tc_sid_map import get_tc_id_to_student_id_map

def join_tc_objects(
        df:DataFrame, 
        df_event:DataFrame, 
        df_apmt:DataFrame, 
        df_opps:DataFrame,
        df_user_act:DataFrame,
        #df_py:DataFrame,
        config:Config,
        acad_year:int
    ) -> DataFrame:
    """
    Joining transformed dataframes for sessions, events, opportunities and user actions. 

    Parameters
    ----------
    df : DataFrame
        DataFrame containing student enrolment data for the academic year.
    df_event : DataFrame
        DataFrame containing transformed TC event data from transform_events function.
    df_apmt : DataFrame
        DataFrame containing transformed TC appointment data from transform_appointments function.
    df_opps : DataFrame
        DataFrame containing transformed TC opportunity data from transform_opportunities function.
    df_user_act : DataFrame
        DataFrame containing transformed TC user actions data from transform_user_actions function.
    #df_py : DataFrame
    #    DataFrame containing transformed TC placement year data from transform_placement_year function.
    config : Config
        PMIS Config object containing configuration settings.
    acad_year : int
        Academic year 

    Returns
    -------
    DataFrame
        Joined DataFrame containing all the transformed TC objects.

    """

    for frame, label in [
        (df, 'Enrolment'),
        (df_apmt, 'Appointments'),
        (df_event, 'Events'),
        (df_opps, 'Opportunities'),
        (df_user_act, 'User Actions'),
        #(df_py, 'Placement Year'),
    ]:
        if frame.empty:
            logging.warning(f"{label} df is empty.")
        else:
            assert AY in frame.columns, f"{label} data is missing academic year column"
            assert (frame[AY] == acad_year).all(), f"{label} data contains records outside of the academic year {acad_year}"

    
    df_tc=Concatenator(
        df_apmt,
        df_event,
        df_opps,
        df_user_act,
        #df_py,
        expected_fields=[TC.OT, TC.S, TC.OID, TC.ATy, TC.TCID],
    ).run()
    
    config.debug_df(df_tc, 'tc_concatenated')

    # map SID     
    stu_map = get_tc_id_to_student_id_map(config)

    df_tc = numeric_series_to_string(df_tc, TC.TCID)
    df_tc [SID]= df_tc[TC.TCID].map(stu_map)


    date_cols = [col for col in [TC.AD, TC.JCD, TC.JPD, TC.JSD] if col in df_tc.columns]
    for col in date_cols:
        df_tc[col] = pd.to_datetime(df_tc[col], errors='coerce')

    if date_cols:
        df_tc['dummy_date_col'] = df_tc[date_cols].bfill(axis=1).iloc[:, 0]
    else:
        df_tc['dummy_date_col'] = pd.NaT

    df_tc['month'] = df_tc['dummy_date_col'].dt.month.map(MonthMap().long)

    df_tc = df_tc.drop(columns=['dummy_date_col'])
    
    # join on SID and service to make aggregations meaningful
    services = df_tc[[TC.S]].drop_duplicates()
    df = df.merge(services, how='cross')
    df_tc=df_tc.merge(
        df,
        on=[SID, TC.S],
        how='outer'
    )
    config.debug_df(df_tc, 'tc_data')
    
    return df_tc




    

