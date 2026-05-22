from pandas import to_datetime, DataFrame
import logging 
from pmis.abbr import * 

def transform_user_actions (df_user_act:DataFrame, config)-> dict:

    """
    Transforming TC user actions data: standardising column names and data types.

    Parameters
    ----------
    df_user_act : DataFrame
        DataFrame containing user actions data extracted from TC using get_user_actions function.
    config : Config
        PMIS Config object containing configuration settings.
    
    Returns
    -------
    dict
        Dictionary containing the transformed user actions DataFrame (key: 'df_user_act')
        
    """

    if df_user_act.empty:
        logging.warning("Incoming DataFrame (User actions) empty")
        return None
    

    #Get action details

    act_map= {
        SID:SID,
        'user_id':TC.TCID,
        'activity_id':TC.OID,
        'activity_type':TC.ATy, 
        'activity_time':'activity_time',
        AY:AY,
    }

    df_user_act = df_user_act.filter(       
        act_map.keys()
    ).rename(
        columns=act_map
    )
    

    df_user_act.activity_time = to_datetime(
        df_user_act.activity_time.str[:16], 
        format='%Y-%m-%dT%H:%M'
    )
    df_user_act['activity_date']=df_user_act.activity_time.dt.date
    df_user_act['activity_time']=df_user_act.activity_time.dt.time
    df_user_act.drop('activity_time', axis=1, inplace=True)

    df_user_act[TC.OT] = 'user_action'
    df_user_act[TC.S]= 'Careers Service'
 
    config.debug_df(df_user_act, 'tc_user_activity_TRANSFORMED')
    return dict (df_user_act=df_user_act)