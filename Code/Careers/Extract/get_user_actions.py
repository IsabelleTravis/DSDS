from . import get_table
from pmis.etl.classes import TargetConnectSpecs
from pmis.abbr import *
from pmis.etl.transform.temporal import series_date_to_acad_year

from pmis import Config

def get_user_actions(config: Config, acad_year) -> dict:
    """Getting TC User actions data.

    Parameters
    ----------
    config : Config
        PMIS Config object containing configuration settings
    acad_year : int
        Academic year to filter data on (e.g. 2024 for 2024/25 academic year)

    Returns
    -------
    dict
        Dictionary containing DataFrame of TC User actions data filtered to the specified academic year.
    """
    df_user_act = get_table(config, TargetConnectSpecs.USER_ACTIVITY)
    df_user_act.columns = df_user_act.columns.str.lower()

    df_user_act = series_date_to_acad_year(df_user_act, 'activity_time')
    df_user_act = df_user_act[df_user_act[AY]==acad_year].copy()

    A_ID='activity_id'  
    U_ID='user_id' 

    assert A_ID in df_user_act.columns
    assert U_ID in df_user_act.columns

    config.debug_df(df_user_act, 'user_actions')

    return dict(df_user_act=df_user_act)
