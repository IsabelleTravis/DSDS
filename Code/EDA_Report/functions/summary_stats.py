import pandas as pd
from pandas import DataFrame
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pmis.helpers import BrandColours
bc= BrandColours (plt)
import matplotlib.ticker as ticker

def summary_stats_counts(df:DataFrame):

    
    comparison=np.sign(
        (df['date_c_offer']-df['date_u_offer']).dt.days
    )
    
    df[['Uncon_earliest', 'Con_earliest']]=pd.DataFrame({
        'Uncon_earliest':(comparison<0)|(df['date_c_offer'].isna()& df['date_u_offer'].notna()),
        'Con_earliest':(comparison>0)|(df['date_u_offer'].isna()& df['date_c_offer'].notna())
    }, dtype=int)
    

    summary_stats_pa= df.groupby(['acad_year']).count()
  

    
    summary_stats_pa["count_accept_if_con"]=(
        df.groupby("acad_year")
        .apply(lambda g: ((g["date_c_offer"].notnull()) & (g["date_accept"].notnull())).sum())
        )
    summary_stats_pa["count_ins_if_con"]=(
        df.groupby("acad_year")
        .apply(lambda g: ((g["date_c_offer"].notnull()) & (g["date_ins_acc"].notnull())).sum())
        )
    
    summary_stats_pa["count_accept_if_uncon"]=(
        df.groupby("acad_year")
        .apply(lambda g: ((g["date_u_offer"].notnull()) & (g["date_accept"].notnull())).sum())
        )
    summary_stats_pa["count_ins_if_uncon"]=(
        df.groupby("acad_year")
        .apply(lambda g: ((g["date_u_offer"].notnull()) & (g["date_ins_acc"].notnull())).sum())
    )
    summary_stats_pa["count_decline_if_uncon"]=(
        df.groupby("acad_year")
        .apply(lambda g: ((g["date_u_offer"].notnull()) & (g["date_decline"].notnull())).sum())
        )
    summary_stats_pa["count_decline_if_con"]=(
        df.groupby("acad_year")
        .apply(lambda g: ((g["date_c_offer"].notnull()) & (g["date_decline"].notnull())).sum())
        )
    summary_stats_pa["count_wd_if_offer"]=(
        df.groupby("acad_year")
        .apply(lambda g: (((g["date_c_offer"].notnull()) | (g["date_u_offer"].notnull())) & (g["date_withdraw"].notnull())).sum())
        )
    summary_stats_pa["count_wd_if_c_offer"]=(
        df.groupby("acad_year")
        .apply(lambda g: ((g["date_c_offer"].notnull()) & (g["date_withdraw"].notnull())).sum())
        )
    summary_stats_pa["count_wd_if_u_offer"]=(
        df.groupby("acad_year")
        .apply(lambda g: ( (g["date_u_offer"].notnull()) & (g["date_withdraw"].notnull())).sum())
        )
    
    summary_stats_pa["count_wd_no_offer"]=(
        df.groupby("acad_year")
        .apply(lambda g: (((g["date_c_offer"].isnull()) & 
                           (g["date_u_offer"].isnull())) & 
                           (g["date_withdraw"].notnull()) & 
                           (g["date_decline"].isnull())).sum())
        )

   

    summary_stats=summary_stats_pa.reset_index().rename(columns=
                                        {'acad_year': 'Academic Year Beginning',
                                        'date_application':'Total Applications',
                                        'date_accept':'Total Firm Accepts',
                                        'date_u_offer': 'Total Unconditional Offers',                                        
                                        'date_reject': 'Total Rejections',
                                        'date_c_offer': 'Total Conditional Offers',
                                        'date_decline':'Total Declines',
                                        'date_withdraw':'Total Withdrawals',
                                        'date_ins_acc':'Total Insurance Accepts',
                                        'date_registered': 'Total Registrations'
                                        })
    
    


    summary_stats=summary_stats[
        ['Academic Year Beginning',
         'Total Applications',
         'Total Unconditional Offers',
         'Total Conditional Offers',
         'Total Firm Accepts',
         'Total Insurance Accepts',
         'Total Declines',
         'Total Rejections',
         'Total Withdrawals',
         'Total Registrations'
         ]
    ]
    numeric_cols=summary_stats.columns[1:]
    mean_row=pd.DataFrame(summary_stats[numeric_cols].mean().round(0)).T
    mean_row.index=['Average (Mean)']
    mean_row=mean_row.astype(int)
    
    


    mean_row.insert(0, 'Academic Year Beginning', 'Average (Mean)')
    summary_stats=pd.concat([summary_stats, mean_row], ignore_index=False)
    
    avg_row=summary_stats[summary_stats["Academic Year Beginning"]=="Average (Mean)"].iloc[0]

    pct_row=avg_row.copy()
    for col in summary_stats.columns:
        if col=="Academic Year Beginning":
            pct_row[col]="Percent of Applications"
        elif col =="Total Applications":
            pct_row[col]="/"
        else:
            pct_row[col] =f"{avg_row[col]/ avg_row['Total Applications']:.0%}"

    summary_stats=pd.concat([summary_stats, pd.DataFrame([pct_row])], ignore_index=True)

    #print(summary_stats)
    
    return summary_stats

def ss_pc_change(df:DataFrame):
    # print(df)
    ss=df.iloc[0:-2, :].copy()
    print(ss)
    
    ss_percent = ss.copy()
    ss_percent.iloc[:, 1:] = ss_percent.iloc[:, 1:].pct_change() * 100

    print(ss_percent)

    ss_percent=ss_percent.iloc[1:, :]
    ss_percent["Academic Year Beginning"] = ss_percent["Academic Year Beginning"].astype(int)
    ss_percent=ss_percent.set_index("Academic Year Beginning")

    print(ss_percent)
    return ss_percent



    


def plots (df:DataFrame):
    print (f"plots df {df}")
    
    
    summary_stats=df.iloc[:-2,:].copy()

    summary_stats["Academic Year Beginning"] = summary_stats["Academic Year Beginning"].astype(int)

    colors = {
        'deep_pink': '#FF1493',
        'blue': '#1E90FF',
        'orange': '#FFA500',
        'green': '#32CD32',
        'yellow': '#FFD700',
        'purple': '#800080',
        'coral': '#FF7F50',
        'pink': '#FFC0CB',
        'grey': '#808080'
    }

    # Helper function to plot line and regression
    def plot_with_trend(ax, data, x, y, color, label, linestyle=":"):
        sns.lineplot(data=summary_stats, x=x, y=y, ax=ax, color=color, label=label, legend=False)
        sns.regplot(data=summary_stats, x=x, y=y, ax=ax, scatter=False, ci=None,
                    line_kws={"linestyle": linestyle, "color": color})

    # Create subplots
    fig, axes = plt.subplots(2, 3, figsize=(14, 8))

    # Define plot configurations
    plots = [
        (0, 0, 'Total Applications', bc.deep_pink.hex, 'Applications'),
        (0, 1, 'Total Unconditional Offers', bc.blue.hex, 'Unconditional Offers'),
        (0, 1, 'Total Conditional Offers', bc.orange.hex, 'Conditional Offers'),
        (0, 2, 'Total Firm Accepts', bc.green.hex, 'Acceptances'),
        (0, 2, 'Total Insurance Accepts', bc.yellow.hex, 'Insurance'),
        (1, 0, 'Total Rejections', bc.coral.hex, 'Rejections'),
        (1, 1, 'Total Declines', bc.purple.hex, 'Declines'),
        (1, 1, 'Total Withdrawals', bc.muted_pink.hex, 'Withdrawals'),
        (1, 2, 'Total Registrations', bc.grey.hex, 'Registrations'),
    ]

    # Generate plots
    
    for plot in plots:
        row, col, y_col, color, label = plot[:5]
        linestyle = plot[5] if len(plot) > 5 else "-."
        plot_with_trend(axes[row, col], summary_stats, 'Academic Year Beginning', y_col,
                        color, label, linestyle)


    # Set titles
    titles = [
        ("Applications", (0, 0)),
        ("Offers", (0, 1)),
        ("Acceptances", (0, 2)),
        ("Rejections", (1, 0)),
        ("Withdraw/ Decline", (1, 1)),
        ("Registration", (1, 2)),
    ]

    for title, (r, c) in titles:
        axes[r, c].set_title(title)

    # Set axis labels
    for ax in axes.ravel():
        ax.set_ylabel("Count")
        ax.set_xlabel("Date")

    # Adjust specific axis
    axes[1, 2].set_ylim(600, 800)

    # Combine legends
    handles, labels = axes[0, 0].get_legend_handles_labels()
    for a in axes.ravel()[1:]:
        h, l = a.get_legend_handles_labels()
        handles += h
        labels += l

    fig.legend(handles, labels, loc='lower center', ncol=4, bbox_to_anchor=(0.5, -0.01))

    # Final layout adjustments
    sns.despine()
    plt.tight_layout(rect=[0, 0.08, 1, 1])
    #plt.show()

    return plt


    
def plots_pc_change (df:DataFrame):
    print (f"plots df {df}")
    summary_stats=df.reset_index()
    summary_stats['Academic Year Beginning'] = summary_stats['Academic Year Beginning'].astype(int)
      

    



    
    colors = {
        'deep_pink': '#FF1493',
        'blue': '#1E90FF',
        'orange': '#FFA500',
        'green': '#32CD32',
        'yellow': '#FFD700',
        'purple': '#800080',
        'coral': '#FF7F50',
        'pink': '#FFC0CB',
        'grey': '#808080'
    }

    # Helper function to plot line and regression
    def plot_with_trend(ax, data, x, y, color, label, linestyle=":"):
        sns.lineplot(data=summary_stats, x=x, y=y, ax=ax, color=color, label=label, legend=False)
        sns.regplot(data=summary_stats, x=x, y=y, ax=ax, scatter=False, ci=None,
                    line_kws={"linestyle": linestyle, "color": color})
        plt.gca().xaxis.set_major_locator(ticker.MultipleLocator(1))

    # Create subplots
    fig, axes = plt.subplots(3, 2, figsize=(8, 8))

    # Define plot configurations
    plots = [
        (0, 0, 'Total Applications', bc.deep_pink.hex, 'Applications'),
        (0, 1, 'Total Unconditional Offers', bc.blue.hex, 'Unconditional Offers'),
        (0, 1, 'Total Conditional Offers', bc.orange.hex, 'Conditional Offers'),
        (1, 0, 'Total Firm Accepts', bc.green.hex, 'Acceptances'),
        (1, 0, 'Total Insurance Accepts', bc.yellow.hex, 'Insurance'),
        (1, 1, 'Total Rejections', bc.coral.hex, 'Rejections'),
        (2, 0, 'Total Declines', bc.purple.hex, 'Declines'),
        (2, 0, 'Total Withdrawals', bc.muted_pink.hex, 'Withdrawals'),
        (2, 1, 'Total Registrations', bc.grey.hex, 'Registrations'),
    ]

    # Generate plots
    
    for plot in plots:
        row, col, y_col, color, label = plot[:5]
        linestyle = plot[5] if len(plot) > 5 else "-."
        plot_with_trend(axes[row, col], summary_stats, 'Academic Year Beginning', y_col,
                        color, label, linestyle)


    # Set titles
    titles = [
        ("Applications", (0, 0)),
        ("Offers", (0, 1)),
        ("Acceptances", (1, 0)),
        ("Rejections", (1, 1)),
        ("Withdraw/ Decline", (2, 0)),
        ("Registration", (2, 1)),
    ]

    for title, (r, c) in titles:
        axes[r, c].set_title(title)

    # Set axis labels
    for ax in axes.ravel():
        ax.set_ylabel("% change since previous year")
        ax.set_xlabel("Date")

    # Combine legends
    handles, labels = axes[0, 0].get_legend_handles_labels()
    for a in axes.ravel()[1:]:
        h, l = a.get_legend_handles_labels()
        handles += h
        labels += l

    fig.legend(handles, labels, loc='lower center', ncol=4, bbox_to_anchor=(0.5, -0.01))

    # Final layout adjustments
    sns.despine()
    plt.tight_layout(rect=[0, 0.08, 1, 1])
    #plt.show()

    return plt


    



