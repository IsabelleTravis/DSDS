from pandas import DataFrame, concat, Timestamp, to_datetime
from datetime import datetime
from sqlalchemy import Engine, select
from pmis import Config
from pmis.abbr import *
from pmis.helpers import AnalysisSession
from pmis.etl.extract import QueryReader
from pmis.etl.transform.temporal import date_to_acad_year
from pmis.tables.ind.applicant import Application as a
from pmis.tables.dim.subject import Aos
from pmis.tables.dim.subject import Subject as sub
from pmis.projects.p2512_SNP_model_build.analysis_table import get_col_keys




def get_future_applications(df: DataFrame, acad_year: int, config:Config, engine_dw:Engine):

    """ 
    Create table of weighted average of predicted enrolments from applications not yet received. To be used to populate SNP analysis table
    
    Parameters
    ----------

    df: DataFrame
        DataFrame of individual applications
    acad_year: int
        Academic year
    config: Config
        Object of configuration settings
    engine_dw:Engine
        Sqlalchemy engine to connect with data warehouse tables.
    
        
    Returns
    -------

    Dictionnary with df and df_future
    
    """

    now = datetime.now()
    ACAD_YEARS = [ay for ay in range(now.year - 4, now.year)]
    df = df

    if (date_to_acad_year(now) +1)!=acad_year:
         return df
         

    query = select(
            a.instance_id,
            a.student_id,
            a.aos_code,
            Aos.short_description,
            Aos.subject_id,
            a.subj,
            a.top_level,
            a.level,
            a.dept,
            a.drc,
            a.mode,
            a.aos_period,
            a.acad_year,
            a.fee_cat_label,
            a.date_application,
            a.has_registered,
            a.prob_enrol
        ).join(
            Aos, a.aos_code==Aos.aos_code 
        ).join(
        sub, Aos.subject_id==sub.subject_id 
        ).where( 
        a.acad_year.in_(ACAD_YEARS)
        )
    with AnalysisSession() as session:
            data = DataFrame(session.execute(query))

    data=QueryReader(engine_dw, query).read()

    data[SNP.D_A]=to_datetime(data[SNP.D_A])

    columns = get_col_keys(df=data, engine_dw=engine_dw)
  
    gb_cols = [col for col in columns if col not in [IID]]

    dfs_future = []
    for i,ay in enumerate(ACAD_YEARS):
        mask = (
                (data[AY]==ay) & 
                (data[SNP.HR] == 'True')& 
                (data[SNP.D_A]> Timestamp(year=ay, month=now.month, day=now.day))
        )

        z_PEF= data.loc[mask].groupby(gb_cols).agg(**{'raw_PEF': (IID, 'nunique')}).reset_index(drop=False)
        z_PEF['weight']= i+1
        
        dfs_future.append(z_PEF)

    df_f:DataFrame = concat(dfs_future, ignore_index=True)

    df_f[SNP.PE] = (df_f['raw_PEF'] * df_f['weight'])/ (df_f['weight'].unique().sum())

    df_f.drop(columns=['raw_PEF', 'weight'], inplace=True)
    gb_cols_final = [col for col in columns if col not in [IID, AY]]
    df_future = df_f.groupby(gb_cols_final)[SNP.PE].sum().reset_index()
    config.debug_df(df_future, 'future_applications_to_add')
    config.debug_df(df, 'forwarded_current_applications')

    return dict(df=df, df_future=df_future)
    







