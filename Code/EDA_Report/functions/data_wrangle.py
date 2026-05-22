from pandas import DataFrame, to_datetime
import pandas as pd

def shape_data(df:DataFrame):
    print(list(df.columns))
    df_long = df.melt(id_vars=["instance_id", "acad_year" ],
                        value_vars=["date_application",
                                    "date_accept",
                                    "date_c_offer",
                                    "date_decline",
                                    "date_ins_acc",
                                    "date_reject",
                                    "date_suspend",
                                    "date_u_offer",
                                    "date_withdraw"],
                        var_name="Column", value_name="Date")
 

    
    df_ts= df_long.groupby(["acad_year","Date","Column"]).size().unstack(fill_value=0)
    return df_ts

def shape_data_aos(df:DataFrame):
    
    df_long = df.melt(id_vars=["instance_id", "acad_year", "description", "aos_code", "short_description" ],
                        value_vars=["date_application",
                                    "date_accept",
                                    "date_c_offer",
                                    "date_decline",
                                    "date_ins_acc",
                                    "date_reject",
                                    "date_suspend",
                                    "date_u_offer",
                                    "date_withdraw",
                                    "date_registered"],
                        var_name="Column", value_name="Date")
 

    
    df_course= df_long.groupby(["acad_year","description", "aos_code", "short_description", "Date","Column"]).size().unstack(fill_value=0)
    return df_course

def days_to_offer (df:DataFrame):

    df['days_to_con']=(df['date_c_offer']-df['date_application']).dt.days
    df['days_to_uncon']=(df['date_u_offer']-df['date_application']).dt.days
    df['days_to_offer']= df[['days_to_con', 'days_to_uncon']].min(axis=1)
    df['accept_flag']= df['date_application'].notnull().astype(int)
    df['ins_flag']=df['date_ins_acc'].notnull().astype(int)
    df['decline_flag']=df['date_decline'].notnull().astype(int)
    outcome_cols = ['date_application', 'date_ins_acc', 'date_decline']
    label_map={
        'date_application': 'Accepted',
        'date_ins_acc': 'Insurance',
        'date_decline': 'Declined',
        
    }
    all_nan_mask=df[outcome_cols].isna().all(axis=1)
    df_off=df[~all_nan_mask].copy()
    
    df_off['flag']=df_off[outcome_cols].idxmax(axis=1).map(label_map)

    return df_off
    
def days_to_offer_regdec (df:DataFrame):

    df['days_to_con']=(df['date_c_offer']-df['date_application']).dt.days
    df['days_to_uncon']=(df['date_u_offer']-df['date_application']).dt.days
    df['days_to_offer']= df[['days_to_con', 'days_to_uncon']].min(axis=1)
    df['accept_flag']= df['date_application'].notnull().astype(int)
    df['ins_flag']=df['date_ins_acc'].notnull().astype(int)
    df['decline_flag']=df['date_decline'].notnull().astype(int)
    df['register_flag']=df['date_registered'].notnull().astype(int)
    outcome_cols = ['date_decline']
    label_map={
        'date_decline': 'Declined',
        'date_registered': 'Registered'
        
    }
    all_nan_mask=df[outcome_cols].isna().all(axis=1)
    df_off_rd=df[~all_nan_mask].copy()
    
    df_off_rd['flag']=df_off_rd[outcome_cols].idxmax(axis=1).map(label_map)

    return df_off_rd
    

# def days_per_stage(df:DataFrame):

#     df=df.copy()
#     df['days_to_con']=(df['date_c_offer']-df['date_active']).dt.days
#     df['days_to_uncon']=(df['date_u_offer']-df['date_active']).dt.days
#     df['days_reject']=(df['date_reject']-df['date_active']).dt.days
#     df['days_accept_c']=(df['date_application']-df['date_c_offer']).dt.days

#     print(df.head())

def application_timeslot (df):

    df['date_active']=pd.to_datetime(df['date_active'], errors='coerce')

    def is_before_xmas(d):
        if pd.isna(d):
            return 0
        try:
            start = pd.Timestamp (year=d.year, month=9, day =26)
            end= pd.Timestamp (year=d.year, month=12, day=25)
            return int(start<=d <= end)
        except Exception:
            return 0
        
    def is_before_feb(d):
        if pd.isna(d):
            return 0
        try:
            if d.month >= 9:  # Sept–Dec: same year start
                start = pd.Timestamp(year=d.year, month=9, day=26)
                end   = pd.Timestamp(year=d.year + 1, month=1, day=30)
            else:              # Jan–Aug: academic year started last year
                start = pd.Timestamp(year=d.year - 1, month=9, day=26)
                end   = pd.Timestamp(year=d.year, month=1, day=31)
            return int(start <= d <= end)
        except Exception:
            return 0

    def summer(d):
        if pd.isna(d):
            return 0
        try:
            start =pd.Timestamp (year=d.year, month=7, day=1 )
            end= pd.Timestamp (year=d.year, month=9, day= 25)
            return int(start<=d <= end)
        except Exception:
            return 0

    df['before_xmas']= df['date_active'].apply(is_before_xmas)
    df['around_clearing'] = df['date_active'].apply(summer)
    df['before_feb']=df['date_active'].apply(is_before_feb)

    df['month_name']=df['date_active'].dt.strftime('%B')
    #month_dummies = pd.get_dummies(df['month_name'])

    #df=pd.concat([df, month_dummies], axis=1)

    #print(df)
    return df













