
from pandas import DataFrame
import logging 
from pmis import Config
from pmis.helpers import MonthMap
from pmis.etl.extract.target_connect.get_tc_sid_map import get_tc_id_to_student_id_map
from pmis.abbr import * 

def transform_events(df_event:DataFrame, config: Config) -> dict:
    """
    Transforming TC event data to create consistent variable naming.
    
    Parameters
    ----------
    df_event : DataFrame
        DataFrame containing event data extracted from Target Connect using get_events function.
    config : Config
        PMIS Config object containing configuration settings.

    Returns
    -------
    dict
        Dictionary containing the transformed event DataFrame (key: 'df_event')
    """
    
    if df_event.empty:
        logging.warning("Incoming DataFrame (Events) empty")
        return None

    #Get Event details
    event_map= {
        SID: SID,
        AY:AY,
        'user_id':TC.TCID,
        'event_booking_id':TC.OID,
        'event_type':TC.ATy,
        'resolved_state':TC.OS,
        'event_title':TC.ATi,
        'employer_id':TC.EmpID,
        'employer_name': TC.EmpN,
        'employer_postcode':TC.EmpPC,
        'employer_size':TC.EmpSiz,
        'business_areas':TC.EmpBA,
        'locations':TC.EmpL,
        'event_date':TC.AD,
        'event_opening_time': TC.ATime,
        'event_state': TC.SS,
        'event_slot_id': TC.ESID,
        'event_location': TC.OL
               
    }
    df_event = df_event.filter(       
        event_map.keys()
    ).rename(
        columns=event_map
    )
    
    df_event[TC.OS] = df_event[TC.OS].fillna('Unknown') 
    
    df_event[TC.OT] = 'event' # Hard coding object type and Service
    df_event[TC.S] = 'Careers Service'
  
    config.debug_df(df_event, 'tc_event_TRANSFORMED')
    return dict (df_event=df_event)
