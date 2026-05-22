from pandas import DataFrame, to_datetime, DatetimeIndex
import pandas as pd
from pmis.etl.transform.temporal import series_date_to_acad_year
from pmis.etl.transform.cleaning import numeric_series_to_string
from pmis.etl.extract.target_connect import get_table
from pandas.errors import EmptyDataError
import logging 
from pmis import Config
from pmis.helpers import MonthMap
from pmis.etl.extract.target_connect.get_tc_sid_map import get_tc_id_to_student_id_map
from pmis.abbr import *

    
def transform_appointments (df_apmt, config) -> dict:

    """ Transforming TC appointment data to create consistent variable naming and formatting of dates.
    
    Parameters
    ----------
    df_apmt : DataFrame
        DataFrame containing appointment data extracted from TC using get_sessions function.
    config : Config
        PMIS Config object containing configuration settings.
        
    Returns
    -------
    dict
        Dictionary containing the transformed appointment DataFrame (key: 'df_apmt')
    """

    # Get appointment bookings
    APMT_MAP = {
        SID:SID,
        'user_id_booking': TC.TCID,
        'appointment_slot_id':TC.OID,
        'service':TC.S, 
        'session_type': TC.ATy,
        'resolved_state_booking': TC.OS,
        'booked_state':TC.SS,
        'Location_booking': TC.OL,
        'booking_id': TC.BID,
        'openingtime_slot':'OpeningTime',
        AY:AY
    }

    df_apmt = df_apmt.filter(APMT_MAP.keys()).rename(columns=APMT_MAP)
    
    df_apmt.OpeningTime = to_datetime(
        df_apmt.OpeningTime.str[:16], 
        format='%Y-%m-%dT%H:%M'
    )
    df_apmt['activity_date']=df_apmt.OpeningTime.dt.date
    df_apmt['activity_time']=df_apmt.OpeningTime.dt.time

    STATE_MAP={
       'Arrived' : 'Attended',
       'Attended' : 'Attended',
       'Available' : 'Available',
       'Booked' : 'Booked',
       'Cancelled' : 'Cancelled',
       'Missed' : 'Missed' 
    }
    df_apmt[TC.OS] =df_apmt[TC.OS].map(STATE_MAP).fillna(df_apmt[TC.OS])
    
    df_apmt[TC.OT] = 'appointment'
    config.debug_df(df_apmt, 'tc_apmt_transformed')

    return dict(df_apmt=df_apmt)