from sqlalchemy import Engine, select

from .import get_table
from pmis.etl.classes import TargetConnectSpecs
from pmis.abbr import *
from pmis import Config
from pmis.etl.transform.temporal import series_date_to_acad_year

def get_sessions(config:Config, acad_year:int) -> dict:
    """Getting Target Connect session data

    Parameters
    ----------
    config : Config
        PMIS Config object containing configuration settings
    acad_year : int
        Academic year to filter data on (e.g. 2024 for 2024/25 academic year)

    Returns
    -------
      dict
            Dictionary containing DataFrame of Target Connect session slot and booking data.
    """
    appointment_slot= get_table(config, TargetConnectSpecs.APPOINTMENT_SLOTS)
    appointment_booking= get_table(config, TargetConnectSpecs.APPOINTMENT_BOOKINGS)
    appointment_slot.columns = appointment_slot.columns.str.lower()
    appointment_booking.columns = appointment_booking.columns.str.lower()
    appointment_slot = series_date_to_acad_year(appointment_slot, 'openingtime')
    appointment_slot = appointment_slot[appointment_slot[AY]==acad_year].copy()

    df = appointment_slot.merge(
          appointment_booking,
          how='left',
          on= TC.ASID,
          suffixes= ("_slot", "_booking")
    )

    #Prefer ST in booking 
    df[TC.ST] = df['session_type_booking'].combine_first(df['session_type_slot'])
    df.drop(columns=['session_type_booking', 'session_type_slot'], inplace=True)
    
    config.debug_df(df, 'df_apmt')

    return dict(df_apmt = df)
