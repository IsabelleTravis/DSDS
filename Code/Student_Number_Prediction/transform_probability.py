from pandas import DataFrame, to_datetime
from pmis import Config
from pmis.abbr import *

def add_acad_year_weighting(df:DataFrame) -> DataFrame:
    """Modify values in is_ and has_ columns to reflect academic year weighting"""
    df[SNP.W] = df[AY].rank(method='dense').astype(int)
    return df

def add_month_of_application(df:DataFrame) -> DataFrame:
    """Add month_of_application column based on date_of_application"""
    df[SNP.M] = df[SNP.D_A].dt.strftime('%B').fillna('UNKNOWN')
    return df

def fix_use_of_acad_year(df:DataFrame, config:Config) -> DataFrame:
    """When building predictions for academic year x, 
    the df will at this point hold data from {x-n, x-n+1, ..., x-1}
    where n is the number of historic years used .

    This function fixes the date actuals to be in the actual target year
    and then fixes the AY column too. 
    """
    acad_year = int(df[AY].max() +1)
    
    years_diff = - df[AY] + acad_year
    # Vectorized year addition - much faster than apply()
    df[Dt.A] = to_datetime({
        'year': df[Dt.A].dt.year + years_diff,
        'month': df[Dt.A].dt.month,
        'day': df[Dt.A].dt.day
    }, errors='coerce')
    df[AY] = acad_year
    config.debug_df(df, 'fixed_acad_year')
    return df

