import pandas as pd
from pandas import DataFrame

def pct(x):
    return int(round(x*100,0))



def tidy_prob_table (df:DataFrame, columns, rename_columns:dict={}, dp:int=2):
    """ Pass outcomes df after running likelihoods() function"""
        
    df=df[columns]
    df=df.rename(columns={**rename_columns,
                          'acad_year':'Academic Year'})
    df=df.reset_index()
    df['acad_year']=df['acad_year'].astype(int)
    df=df.round(dp)
    return df

def weighting(df:DataFrame):
    df=df.reset_index()
    df['weighting'] = df['acad_year'].rank(method='dense').astype(int)
    selected_cols = df.iloc[:, 1:-1]
    df_weighted = selected_cols.mul(df['weighting'], axis=0)
    df_w_average= pd.DataFrame([df.mean(axis=0)])
    # df.to_csv(r'H:\Reports\pre_weighting.csv')
    # df_weighted.to_csv(r'H:\Reports\weighting.csv')
    # df_w_average.to_csv(r'H:\Reports\w_average.csv')
    return df_w_average

