from pandas import concat

from .import get_table
from pmis.etl.classes import TargetConnectSpecs
from pmis.abbr import * 
from pmis import Config
from pmis.etl.transform.cleaning import numeric_series_to_string

def get_tc_id_to_student_id_map(config:Config) -> dict:
    """Getting map from tc id to student_id

    Parameters
    ----------

    config : Config
        PMIS Config object containing configuration settings

    Returns
    -------
    dict
        Dictionary mapping Target Connect user ids to student ids.


    """
    # Mapping for tc user to student_id
    stu_map_cols = {
        'User_Id': TC.TCID,
        'Student_Number': SID
    } 

    df_map = concat([
        get_table(config, TargetConnectSpecs.STUDENT_IDS),
        get_table(config, TargetConnectSpecs.STUDENTS),
    ])
    config.debug_df(df_map, 'tc_student_id_map_raw')

    df_map = df_map.filter(stu_map_cols.keys()).rename(columns=stu_map_cols).drop_duplicates()

    df_map[SID] = df_map[SID].astype(str).str[-6:]  # keep last 6 digits only

    for col in df_map.columns:
        df_map = numeric_series_to_string(df_map, col)

    config.debug_df(df_map, 'numeric to string')
    df_map[SID] = df_map[SID].str.zfill(6)
    df_map = df_map.drop_duplicates()

    stu_map = {a:b for a, b in df_map.values.tolist()}
    
    
    return stu_map
