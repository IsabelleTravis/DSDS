from . import get_table
from pmis.etl.classes import TargetConnectSpecs
from pmis.abbr import *
from pmis.etl.transform.temporal import series_date_to_acad_year

from pmis import Config

def get_events(config:Config, acad_year:int)-> dict:
    """Getting Target Connect Events data.

    Parameters
    ----------
    config : Config
        PMIS Config object containing configuration settings
    acad_year : int
        Academic year to filter data on (e.g. 2024 for 2024/25 academic year)

    Returns
    ------- 
    dict
        Dictionary containing DataFrame of event data with employer details (key: 'df_event')

    """
    event_booking = get_table(config, TargetConnectSpecs.EVENT_BOOKINGS)
    event_slot= get_table(config, TargetConnectSpecs.EVENT_SLOTS)
    employer = get_table(config, TargetConnectSpecs.OPPORTUNITIES) # taken from OPPORTUNITIES not ORGANISATIONS for consistency
    
    event_booking.columns = event_booking.columns.str.lower()
    event_slot.columns = event_slot.columns.str.lower()
    employer.columns = employer.columns.str.lower()

    event_slot = series_date_to_acad_year(event_slot, 'event_date')
    event_slot = event_slot[event_slot[AY]==acad_year].copy()

    df = event_slot.merge(
          event_booking,
          how='left',
          on= TC.ESID,
          suffixes= ("","_x")
    )
    config.debug_df(df, 'tc_event') 
    df= df.merge(
        employer[[TC.EmpN, TC.E_L, TC.EmpPC, TC.EmpSiz, 'business_areas', TC.EmpID]],
        how='left',
        on=TC.EmpN,
    )

    config.debug_df(df, 'tc_event_w_employers') 
    return dict(df_event=df)
