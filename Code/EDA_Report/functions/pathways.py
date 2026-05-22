import pandas as pd
from pandas import DataFrame

import matplotlib.pyplot as plt
import networkx as nx

import os
os.environ["PATH"] += os.pathsep + r"C:\Users\isabelle.travis\venv\Lib\site-packages\Graphviz-13.1.2-win64\bin"

def group_by_year (df:DataFrame):
   print(df)
    
   df["date_con_only"] = df.loc[df["date_u_offer"].isna(), "date_c_offer"]
   df["date_uncon_only"] = df.loc[df["date_c_offer"].isna(), "date_u_offer"]
   df['date_c_with_later_u'] = df.apply(
   lambda row: row['date_c_offer']
   if pd.notna(row['date_c_offer']) 
      and pd.notna(row['date_u_offer']) 
      and row['date_c_offer'] <= row['date_u_offer']
   else pd.NaT,
   axis=1
   )
   df['date_u_with_later_c'] = df.apply(
   lambda row: row['date_u_offer']
   if pd.notna(row['date_u_offer']) 
      and pd.notna(row['date_c_offer']) 
      and row['date_u_offer'] < row['date_c_offer']
   else pd.NaT,
   axis=1
   )

   check = df[['date_con_only', 'date_uncon_only', 'date_c_with_later_u', 'date_u_with_later_c']].notna().sum(axis=1)
   assert (check <= 1).all(), "Some rows have more than one date column populated!"

    #df.to_csv(r'H:\Reports\raw.csv')

   

   
   
   def add_counts (df, simple_cols=None, conditional_cols=None):
      """
      Build a grouped DataFrame by 'acad_year' with both simple and conditional counts.
      
      Parameters
      ----------
      df : pd.DataFrame
         Original DataFrame.
      simple_cols : list of str, optional
         Columns for simple non-NA counts.
      conditional_cols : dict, optional
         Dictionary of column_name -> lambda(df) returning boolean Series.
      
      Returns
      -------
      pd.DataFrame
         Grouped DataFrame with all count columns.
      """
      # Start with total rows per month_name
      grouped = df.groupby('acad_year').size().to_frame("Total")
    
      # Add simple counts
      if simple_cols:
            for out_col, df_col in simple_cols.items():
                  grouped[out_col] = df.groupby('acad_year')[df_col].count()
         
      # Add conditional counts
      if conditional_cols:
         for col_name, mask_func in conditional_cols.items():
               mask = mask_func(df)
               grouped[col_name] = df[mask].groupby('acad_year').size().reindex(grouped.index, fill_value=0)
      
      return grouped
         

   simple_cols = {
    "c_only": "date_con_only",
    "c_with_u": "date_c_with_later_u",
    "u_only": "date_uncon_only",
    "u_with_c": "date_u_with_later_c",
   }

   #### Helper Masks

   def no_offer (df):
       return df['date_c_offer'].isnull() & df["date_u_offer"].isnull()
   
   def all_conditional (df):
       return df["date_con_only"].notnull()|df["date_c_with_later_u"].notnull()
   
   def all_unconditional (df):
       return df["date_uncon_only"].notnull()|df["date_u_with_later_c"].notnull()
   
   def firm_accept (df):
       return df["date_accept"].notnull() & df['date_ins_acc'].isnull()
   
   def no_accept (df):
       return df["date_accept"].isnull() & df['date_ins_acc'].isnull()
   
   def withdraw_decline (df):
       return df["date_withdraw"].notnull() | df["date_decline"].notnull()
   
   def withdraw_dedupe (df):
       return df["date_withdraw"].notnull() & df["date_decline"].isnull()
   
   def no_neg(df): 
      return df["date_withdraw"].isnull() & df["date_decline"].isnull() & df['date_reject'].isnull()
   
   def conditional_accept (df):
       return df['date_con_only'].notnull() & firm_accept(df)
   
   def conditional_ins (df):
       return df['date_con_only'].notnull() &df['date_ins_acc'].notnull()
   
   def unconditional_accept (df):
       return df['date_uncon_only'].notnull() & firm_accept(df)
   
   def unconditional_ins (df):
       return df['date_uncon_only'].notnull() &df['date_ins_acc'].notnull()
   
   def unconditional_secondary_ca (df):
       return df['date_c_with_later_u'].notnull() & firm_accept(df)

   def unconditional_secondary_ci (df):
       return df['date_c_with_later_u'].notnull() & df['date_ins_acc'].notnull()
   
   def conditional_secondary_ua (df):
       return df['date_u_with_later_c'].notnull() & firm_accept(df)

   def conditional_secondary_ui (df):
       return df['date_u_with_later_c'].notnull() & df['date_ins_acc'].notnull()
   

      

   #### Dictionary of pathways
   conditional_cols= {
      "application": lambda df: all_conditional(df)| all_unconditional(df)| df["date_withdraw"].notnull()|df['date_reject'].notnull(),
      "withdraw_only":lambda df: no_offer(df) & df ["date_withdraw"].notnull(),
      "rej_only": lambda df: no_offer(df) & df ["date_reject"].notnull(),

      # Level 1. Conditional Offers

      "accept_c": lambda df: all_conditional(df) & firm_accept(df),
      "insurance_c" : lambda df: all_conditional(df) & df['date_ins_acc'].notnull(),
      "decline_c": lambda df: all_conditional(df) & no_accept(df) & withdraw_decline(df),
      "noresponse_c":lambda df: all_conditional(df) & no_accept(df) & no_neg(df),

      #Level 1. Unconditional Offers

      "accept_u": lambda df: all_unconditional(df) & firm_accept(df),
      "insurance_u": lambda df: all_unconditional(df) & df['date_ins_acc'].notnull(),
      "decline_u": lambda df: all_unconditional(df) & no_accept(df) & withdraw_decline(df),
      #"withdraw_u": lambda df: all_unconditional(df) & no_accept(df) & withdraw_dedupe(df),
      "noresponse_u": lambda df: all_unconditional(df) & no_accept(df) & no_neg(df,),

      ##Level 2. Conditional Accept

      "offer2_c_a": lambda df: unconditional_secondary_ca (df),
      "register_c_a": lambda df: conditional_accept(df) & df['date_registered'].notnull(),
      "reject_c_a": lambda df: conditional_accept(df) & df['date_reject'].notnull(),
      "decline_c_a": lambda df: conditional_accept(df) & withdraw_decline(df),      
      #"withdraw_c_a": lambda df: conditional_accept(df) & withdraw_dedupe(df),
      "noresponse_c_a": lambda df: conditional_accept(df) & no_neg(df),

      ##Level 2. Conditional Insurance

      "offer2_c_i": lambda df: unconditional_secondary_ci(df),
      "register_c_i": lambda df: conditional_ins (df) & df['date_registered'].notnull(),
      "reject_c_i": lambda df: conditional_ins (df) & df['date_reject'].notnull(),
      "decline_c_i": lambda df: conditional_ins (df) & withdraw_decline(df),
      #"withdraw_c_i": lambda df: conditional_ins (df) & withdraw_dedupe (df),
      "noresponse_c_i": lambda df: conditional_ins (df) & no_neg(df),

      ##Level 2. Unconditional Accept

      "offer2_u_a": lambda df: conditional_secondary_ua(df),
      "register_u_a": lambda df: unconditional_accept(df) & df['date_registered'].notnull(),
      "reject_u_a": lambda df: unconditional_accept(df) & df['date_reject'].notnull(),
      "decline_u_a": lambda df: unconditional_accept(df) & withdraw_decline(df),      
      #"withdraw_u_a": lambda df: unconditional_accept(df) & withdraw_dedupe(df),
      "noresponse_u_a": lambda df: unconditional_accept(df) & no_neg(df) & df['date_registered'].isnull(),

      ##Level 2. Unconditional Insurance

      "offer2_u_i": lambda df: conditional_secondary_ui(df),
      "register_u_i": lambda df: unconditional_ins(df) & df['date_registered'].notnull(),
      "reject_u_i": lambda df: unconditional_ins(df) & df['date_reject'].notnull(),
      "decline_u_i": lambda df: unconditional_ins(df) & withdraw_decline(df),      
      #"withdraw_u_i": lambda df: unconditional_ins(df) & withdraw_dedupe(df),
      "noresponse_u_i": lambda df: unconditional_ins(df) & no_neg(df),

      ###Level 3. Conditional Accept Unconditional

      "register_c_a_u" : lambda df: unconditional_secondary_ca(df) & df['date_registered'].notnull(),
      "reject_c_a_u": lambda df: unconditional_secondary_ca(df) & df['date_reject'].notnull()& df['date_registered'].isnull(),
      "decline_c_a_u": lambda df: unconditional_secondary_ca(df) & withdraw_decline(df) &df['date_registered'].isnull(),
      #"withdraw_c_a_u": lambda df: unconditional_secondary_ca(df) & withdraw_dedupe(df)&df['date_registered'].isnull(),
      "noresponse_c_a_u": lambda df: unconditional_secondary_ca(df) & no_neg(df) &df['date_registered'].isnull(),

      ###Level 3. Conditional Insurance Unconditional

      "register_c_i_u" : lambda df: unconditional_secondary_ci(df) & df['date_registered'].notnull(),
      "reject_c_i_u": lambda df: unconditional_secondary_ci(df) & df['date_reject'].notnull()&df['date_registered'].isnull(),
      "decline_c_i_u": lambda df: unconditional_secondary_ci(df) & withdraw_decline(df) &df['date_registered'].isnull(), 
      #"withdraw_c_i_u": lambda df: unconditional_secondary_ci(df) & withdraw_dedupe(df)&df['date_registered'].isnull(),
      "noresponse_c_i_u": lambda df: unconditional_secondary_ci(df) & no_neg(df) &df['date_registered'].isnull(),

      ###Level 3. Unconditional Accept conditional

      "register_u_a_c" : lambda df: conditional_secondary_ua(df) & df['date_registered'].notnull(),
      "reject_u_a_c": lambda df: conditional_secondary_ua(df) & df['date_reject'].notnull()&df['date_registered'].isnull(),
      "decline_u_a_c": lambda df: conditional_secondary_ua(df) & withdraw_decline(df) & df['date_registered'].isnull() & df['date_reject'].isnull(),  
      #"withdraw_u_a_c": lambda df: conditional_secondary_ua(df) & withdraw_dedupe(df)&df['date_registered'].isnull(),
      "noresponse_u_a_c": lambda df: conditional_secondary_ua(df) & no_neg(df)&df['date_registered'].isnull(),

      ###Level 3. Unconditional Insurance conditional

      "register_u_i_c" : lambda df: conditional_secondary_ui(df) & df['date_registered'].notnull(),
      "reject_u_i_c": lambda df: conditional_secondary_ui(df) & df['date_reject'].notnull()&df['date_registered'].isnull(),
      "decline_u_i_c": lambda df: conditional_secondary_ui(df) & withdraw_decline(df) &df['date_registered'].isnull() & df['date_reject'].isnull(), 
      #"withdraw_u_i_c": lambda df: conditional_secondary_ui(df) & withdraw_dedupe(df) &df['date_registered'].isnull(),
      "noresponse_u_i_c": lambda df: conditional_secondary_ui(df) & no_neg(df) &df['date_registered'].isnull(),  
   }
   grouped=add_counts(df, simple_cols=simple_cols, conditional_cols=conditional_cols)  
   print(f'grouped: {grouped[['offer2_c_a', 'noresponse_c_a']]}') 
  # grouped= grouped +1
   return grouped

def group_by_month (df:DataFrame):
    
   df["date_con_only"] = df.loc[df["date_u_offer"].isna(), "date_c_offer"]
   df["date_uncon_only"] = df.loc[df["date_c_offer"].isna(), "date_u_offer"]
   df['date_c_with_later_u'] = df.apply(
   lambda row: row['date_c_offer']
   if pd.notna(row['date_c_offer']) 
      and pd.notna(row['date_u_offer']) 
      and row['date_c_offer'] <= row['date_u_offer']
   else pd.NaT,
   axis=1
   )
   df['date_u_with_later_c'] = df.apply(
   lambda row: row['date_u_offer']
   if pd.notna(row['date_u_offer']) 
      and pd.notna(row['date_c_offer']) 
      and row['date_u_offer'] < row['date_c_offer']
   else pd.NaT,
   axis=1
   )

   check = df[['date_con_only', 'date_uncon_only', 'date_c_with_later_u', 'date_u_with_later_c']].notna().sum(axis=1)
   assert (check <= 1).all(), "Some rows have more than one date column populated!"

    #df.to_csv(r'H:\Reports\raw.csv')

   

   
   
   def add_counts (df, simple_cols=None, conditional_cols=None):
      """
      Build a grouped DataFrame by 'month_name' with both simple and conditional counts.
      
      Parameters
      ----------
      df : pd.DataFrame
         Original DataFrame.
      simple_cols : list of str, optional
         Columns for simple non-NA counts.
      conditional_cols : dict, optional
         Dictionary of column_name -> lambda(df) returning boolean Series.
      
      Returns
      -------
      pd.DataFrame
         Grouped DataFrame with all count columns.
      """
      # Start with total rows per month_name
      grouped = df.groupby(['aos_code', 'aos_period', 'month_name', 'fee_cat_label']).size().to_frame("Total")
    
      # Add simple counts
      if simple_cols:
            for out_col, df_col in simple_cols.items():
                  grouped[out_col] = df.groupby(['aos_code', 'aos_period', 'month_name', 'fee_cat_label'])[df_col].count()
         
      # Add conditional counts
      if conditional_cols:
         for col_name, mask_func in conditional_cols.items():
               mask = mask_func(df)
               grouped[col_name] = df[mask].groupby(['aos_code', 'aos_period', 'month_name', 'fee_cat_label']).size().reindex(grouped.index, fill_value=0)
      
      return grouped
         

   simple_cols = {
    "c_only": "date_con_only",
    "c_with_u": "date_c_with_later_u",
    "u_only": "date_uncon_only",
    "u_with_c": "date_u_with_later_c",
   }

   #### Helper Masks

   def no_offer (df):
       return df['date_c_offer'].isnull() & df["date_u_offer"].isnull()
   
   def all_conditional (df):
       return df["date_con_only"].notnull()|df["date_c_with_later_u"].notnull()
   
   def all_unconditional (df):
       return df["date_uncon_only"].notnull()|df["date_u_with_later_c"].notnull()
   
   def firm_accept (df):
       return df["date_accept"].notnull() & df['date_ins_acc'].isnull()
   
   def no_accept (df):
       return df["date_accept"].isnull() & df['date_ins_acc'].isnull()
   
   def withdraw_decline (df):
       return df["date_withdraw"].notnull() | df["date_decline"].notnull()
   
   def withdraw_dedupe (df):
       return df["date_withdraw"].notnull() & df["date_decline"].isnull()
   
   def no_neg(df): 
      return df["date_withdraw"].isnull() & df["date_decline"].isnull() & df['date_reject'].isnull()
   
   def conditional_accept (df):
       return df['date_con_only'].notnull() & firm_accept(df)
   
   def conditional_ins (df):
       return df['date_con_only'].notnull() &df['date_ins_acc'].notnull()
   
   def unconditional_accept (df):
       return df['date_uncon_only'].notnull() & firm_accept(df)
   
   def unconditional_ins (df):
       return df['date_uncon_only'].notnull() &df['date_ins_acc'].notnull()
   
   def unconditional_secondary_ca (df):
       return df['date_c_with_later_u'].notnull() & firm_accept(df)

   def unconditional_secondary_ci (df):
       return df['date_c_with_later_u'].notnull() & df['date_ins_acc'].notnull()
   
   def conditional_secondary_ua (df):
       return df['date_u_with_later_c'].notnull() & firm_accept(df)

   def conditional_secondary_ui (df):
       return df['date_u_with_later_c'].notnull() & df['date_ins_acc'].notnull()
   

      

   #### Dictionary of pathways
   conditional_cols= {
      "application": lambda df: all_conditional(df)| all_unconditional(df)| df["date_withdraw"].notnull()|df['date_reject'].notnull(),
       
      "withdraw_only":lambda df: no_offer(df) & df ["date_withdraw"].notnull(),
      "rej_only": lambda df: no_offer(df) & df ["date_reject"].notnull(),

      # Level 1. Conditional Offers

      "accept_c": lambda df: all_conditional(df) & firm_accept(df),
      "insurance_c" : lambda df: all_conditional(df) & df['date_ins_acc'].notnull(),
      "decline_c": lambda df: all_conditional(df) & no_accept(df) & withdraw_decline(df),
      "noresponse_c":lambda df: all_conditional(df) & no_accept(df) & no_neg(df),

      #Level 1. Unconditional Offers

      "accept_u": lambda df: all_unconditional(df) & firm_accept(df),
      "insurance_u": lambda df: all_unconditional(df) & df['date_ins_acc'].notnull(),
      "decline_u": lambda df: all_unconditional(df) & no_accept(df) & withdraw_decline(df),
      #"withdraw_u": lambda df: all_unconditional(df) & no_accept(df) & withdraw_dedupe(df),
      "noresponse_u": lambda df: all_unconditional(df) & no_accept(df) & no_neg(df,),

      ##Level 2. Conditional Accept

      "offer2_c_a": lambda df: unconditional_secondary_ca (df),
      "register_c_a": lambda df: conditional_accept(df) & df['date_registered'].notnull(),
      "reject_c_a": lambda df: conditional_accept(df) & df['date_reject'].notnull(),
      "decline_c_a": lambda df: conditional_accept(df) & withdraw_decline(df),      
      #"withdraw_c_a": lambda df: conditional_accept(df) & withdraw_dedupe(df),
      "noresponse_c_a": lambda df: conditional_accept(df) & no_neg(df),

      ##Level 2. Conditional Insurance

      "offer2_c_i": lambda df: unconditional_secondary_ci(df),
      "register_c_i": lambda df: conditional_ins (df) & df['date_registered'].notnull(),
      "reject_c_i": lambda df: conditional_ins (df) & df['date_reject'].notnull(),
      "decline_c_i": lambda df: conditional_ins (df) & withdraw_decline(df),
      #"withdraw_c_i": lambda df: conditional_ins (df) & withdraw_dedupe (df),
      "noresponse_c_i": lambda df: conditional_ins (df) & no_neg(df),

      ##Level 2. Unconditional Accept

      "offer2_u_a": lambda df: conditional_secondary_ua(df),
      "register_u_a": lambda df: unconditional_accept(df) & df['date_registered'].notnull(),
      "reject_u_a": lambda df: unconditional_accept(df) & df['date_reject'].notnull(),
      "decline_u_a": lambda df: unconditional_accept(df) & withdraw_decline(df),      
      #"withdraw_u_a": lambda df: unconditional_accept(df) & withdraw_dedupe(df),
      "noresponse_u_a": lambda df: unconditional_accept(df) & no_neg(df) & df['date_registered'].isnull(),

      ##Level 2. Unconditional Insurance

      "offer2_u_i": lambda df: conditional_secondary_ui(df),
      "register_u_i": lambda df: unconditional_ins(df) & df['date_registered'].notnull(),
      "reject_u_i": lambda df: unconditional_ins(df) & df['date_reject'].notnull(),
      "decline_u_i": lambda df: unconditional_ins(df) & withdraw_decline(df),      
      #"withdraw_u_i": lambda df: unconditional_ins(df) & withdraw_dedupe(df),
      "noresponse_u_i": lambda df: unconditional_ins(df) & no_neg(df),

      ###Level 3. Conditional Accept Unconditional

      "register_c_a_u" : lambda df: unconditional_secondary_ca(df) & df['date_registered'].notnull(),
      "reject_c_a_u": lambda df: unconditional_secondary_ca(df) & df['date_reject'].notnull()& df['date_registered'].isnull(),
      "decline_c_a_u": lambda df: unconditional_secondary_ca(df) & withdraw_decline(df) &df['date_registered'].isnull(),
      #"withdraw_c_a_u": lambda df: unconditional_secondary_ca(df) & withdraw_dedupe(df)&df['date_registered'].isnull(),
      "noresponse_c_a_u": lambda df: unconditional_secondary_ca(df) & no_neg(df) &df['date_registered'].isnull(),

      ###Level 3. Conditional Insurance Unconditional

      "register_c_i_u" : lambda df: unconditional_secondary_ci(df) & df['date_registered'].notnull(),
      "reject_c_i_u": lambda df: unconditional_secondary_ci(df) & df['date_reject'].notnull()&df['date_registered'].isnull(),
      "decline_c_i_u": lambda df: unconditional_secondary_ci(df) & withdraw_decline(df) &df['date_registered'].isnull(), 
      #"withdraw_c_i_u": lambda df: unconditional_secondary_ci(df) & withdraw_dedupe(df)&df['date_registered'].isnull(),
      "noresponse_c_i_u": lambda df: unconditional_secondary_ci(df) & no_neg(df) &df['date_registered'].isnull(),

      ###Level 3. Unconditional Accept conditional

      "register_u_a_c" : lambda df: conditional_secondary_ua(df) & df['date_registered'].notnull(),
      "reject_u_a_c": lambda df: conditional_secondary_ua(df) & df['date_reject'].notnull()&df['date_registered'].isnull(),
      "decline_u_a_c": lambda df: conditional_secondary_ua(df) & withdraw_decline(df) & df['date_registered'].isnull() & df['date_reject'].isnull(),  
      #"withdraw_u_a_c": lambda df: conditional_secondary_ua(df) & withdraw_dedupe(df)&df['date_registered'].isnull(),
      "noresponse_u_a_c": lambda df: conditional_secondary_ua(df) & no_neg(df)&df['date_registered'].isnull(),

      ###Level 3. Unconditional Insurance conditional

      "register_u_i_c" : lambda df: conditional_secondary_ui(df) & df['date_registered'].notnull(),
      "reject_u_i_c": lambda df: conditional_secondary_ui(df) & df['date_reject'].notnull()&df['date_registered'].isnull(),
      "decline_u_i_c": lambda df: conditional_secondary_ui(df) & withdraw_decline(df) &df['date_registered'].isnull() & df['date_reject'].isnull(), 
      #"withdraw_u_i_c": lambda df: conditional_secondary_ui(df) & withdraw_dedupe(df) &df['date_registered'].isnull(),
      "noresponse_u_i_c": lambda df: conditional_secondary_ui(df) & no_neg(df) &df['date_registered'].isnull(),  
   }
   grouped=add_counts(df, simple_cols=simple_cols, conditional_cols=conditional_cols)   

   #assert (grouped['application'] == grouped.iloc[: ,2:].sum(axis=1)).all(), "Totals don't match"
   #print( list(grouped.columns))
   print (grouped)

   grouped.to_csv(r'H:\Reports\monthly_pathways.csv')
   return grouped
