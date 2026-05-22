from . import get_table
from pmis.etl.classes import TargetConnectSpecs
from pmis.abbr import *
from pmis.etl.transform.temporal import series_date_to_acad_year
from pmis import Config
from pandas import to_datetime

def get_opportunities(config:Config, acad_year:int)-> dict:
    """
    Get TC Opportunities from opportunity and placement tables, joined with employer and engagement data.

    Parameters
    ----------
    config : Config
        PMIS Config object containing configuration settings
    acad_year : int
        Academic year to filter data on (e.g. 2024 for 2024/25 academic year)

    Returns
    -------
    dict
        Dictionary containing DataFrame of opportunity data with employer and engagement details (key: 'df_opps')
    """
    opportunities =get_table(config, TargetConnectSpecs.OPPORTUNITIES)
    opportunities.columns = opportunities.columns.str.lower()
    opportunities = opportunities[opportunities['state']!='rejected']
    opportunities = opportunities.rename(columns={'user_id': TC.TCID})
    

    employers = get_table(config, TargetConnectSpecs.ORGANISATIONS )  
    employers.columns = employers.columns.str.lower()
    

    job_views = get_table(config, TargetConnectSpecs.JOB_VIEWS)
    job_views.columns = job_views.columns.str.lower()
    job_views=job_views.rename(columns={'user_id': TC.TCID})
    

    placement_opp= get_table(config=Config(), tc_object=TargetConnectSpecs.PLACEMENTS)
    placement_opp.columns = placement_opp.columns.str.lower()
    placement_opp= placement_opp[placement_opp[TC.SchID]!=32]
    placement_opp= placement_opp.rename(columns={'user_id': TC.TCID, 'placement_name' : 'title'})
        
    ### merge to form one df 

    df= opportunities.merge(
        employers[[TC.EmpID, TC.EmpN, 'recruitment_agency', 'employer_tag']],
        how='left',
        on=[TC.EmpID, TC.EmpN]
    )
    df.to_csv(r'tc_opp_merge1.csv', index=False)

    df_jobs= df.merge(
        job_views,
        how='left',
        on=[TC.JID]
    )
    df_jobs.to_csv(r'tc_opp_merge2.csv', index=False)

    df_opps= placement_opp.merge(
        df_jobs, 
        how= 'outer', 
        on=[TC.EmpID, TC.EmpN, TC.JID, 'title', TC.TCID])

    df_opps['scheme_name']= df_opps['scheme_name'].fillna(df_opps.groupby([TC.JID, 'title'])['scheme_name'].transform('first'))

    for col in df_opps.columns:
        if 'date' in col:
            df_opps[col] = to_datetime(df_opps[col], errors='coerce')

    df_opps.activity_time = to_datetime(
        df_opps.activity_time.str[:16], 
        format='%Y-%m-%dT%H:%M'
    )
    df_opps[TC.AD]=df_opps.activity_time.dt.date
    df_opps[TC.ATime]=df_opps.activity_time.dt.time

    df_opps= series_date_to_acad_year(df_opps, TC.AD, AY)
    
    df_opps = df_opps[df_opps[AY]==acad_year]

    config.debug_df(df_opps, 'get_opportunities')

    return dict(df_opps=df_opps)







