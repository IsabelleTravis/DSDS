import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from pandas import DataFrame
from matplotlib.dates import DateFormatter, DayLocator
import matplotlib.dates as mdates
import datetime
from pmis.helpers import BrandColours, BRAND_COLOURS
import seaborn as sns
import pandas as pd
import numpy as np



def plot_cumul_pct (df_ts:DataFrame):
    
    #print(df_ts.head())
    data=df_ts.reset_index()

    order_col= ['acad_year', 'Date', 'date_application', 'date_c_offer', 'date_u_offer', 'date_accept', 'date_ins_acc', 'date_withdraw', 'date_decline', 'date_reject']
    new_order= order_col + [col for col in data.columns if col not in order_col]
    data=data[new_order]

    data['acad_year_start'] = data['Date'].dt.year.where(data['Date'].dt.month >=9, data['Date'].dt.year - 1)
    data ['day_of_acad_year'] = (
        (data['Date'] - pd.to_datetime((data['acad_year']-1).astype(str) + '-09-01')).dt.days
    )


    start_date = pd.to_datetime((data['acad_year'].min() - 1).astype(str) + '-09-01')

    # mapping from day_of_acad_year to actual date
    data['acad_date'] = start_date + pd.to_timedelta(data['day_of_acad_year'], unit='D')
    
    print(data.head())

    data=data[data['acad_year']>=2021]
    data = data.sort_values(by=['acad_year', 'day_of_acad_year'])

    # data['decline_cumul']=data.groupby('acad_year')['date_decline'].cumsum()
    # data['active_cumul']=data.groupby('acad_year')['date_active'].cumsum()

    
    for col in data.columns[2:10]:
        cumul_sum = data.groupby('acad_year')[col].cumsum()
        total_sum = data.groupby('acad_year')[col].transform('sum')
        data[f'{col}_cumul_pct'] = cumul_sum / total_sum * 100

    cumul_cols = [col for col in data.columns if col.endswith('_cumul_pct')]

    n = len(cumul_cols)

    print(cumul_cols)
    print (n)

    ncols = 4 # portrait/ landscape!
    nrows = int(np.ceil(n / ncols))

    fig, axes = plt.subplots(nrows=nrows, ncols=ncols, figsize=(14, 10), sharex=True)
    
    axes= axes.flatten()

    palettes = [
    sns.dark_palette("blue", n_colors=6),
    sns.dark_palette("red", n_colors=6),
    sns.dark_palette("seagreen", n_colors=6),
    sns.dark_palette("blueviolet", n_colors=6),
    sns.dark_palette("orange", n_colors=6),
    sns.dark_palette("yellow", n_colors=6),  
    sns.dark_palette("magenta", n_colors=6),
    sns.dark_palette("deepskyblue", n_colors=6)      
]
    
    # Ensure day_of_acad_year runs from 0 to 365
    data['day_of_acad_year'] = (data['acad_date'] - start_date).dt.days

    # Find the first day of each month within your academic year
    month_starts = pd.date_range(start=start_date, end=start_date + pd.Timedelta(days=365), freq='MS')

    #data.to_csv(r'H:\Reports\cumul_pc.csv')

    # Convert to "day_of_acad_year" scale
    tick_days = [(d - start_date).days for d in month_starts]
    tick_labels = [d.strftime('%b') for d in month_starts]

    # Now plot as before
    for ax, col, pal in zip(axes, cumul_cols, palettes):
        sns.lineplot(
            x='day_of_acad_year',
            y=col,
            hue='acad_year',
            data=data,
            ax=ax,
            palette=pal
        )
        ax.set_xlim(0, 365)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.set_ylabel('%')
        ax.set_xlabel('Month')

        ax.set_yticks([0, 10, 20, 30,40,50, 60, 70, 80,90,100])
        ax.set_xticks(tick_days)
        ax.xaxis.grid(True)
        ax.set_xticklabels(tick_labels, rotation=45)

        for y in [0, 10, 20, 30,40,50, 60, 70, 80,90,100]:
            ax.axhline(y, color='grey', linestyle="--", linewidth =0.6, alpha=0.7)
        
        # for y in [25, 50, 75, 100]:
        #     ax.axhline(y, color='grey', linestyle='-', linewidth=0.8, alpha=0.7)

    axes[0].set_title("Applications per day")
    axes[1].set_title("Conditional Offers per day")
    axes[2].set_title("Unconditional Offers per day")
    axes[3].set_title("Firm Acceptances per day")
    axes[4].set_title("Insurance Acceptances per day")
    axes[5].set_title("Withdrawals per day")
    axes[6].set_title("Declines per day")
    axes[7].set_title("Rejections per day")

    fig.suptitle("Cumulative Percentages:")
    fig.tight_layout()
    #plt.show()
    return plt

def plot_cumul (df_ts:DataFrame):
    
    #print(df_ts.head())
    data=df_ts.reset_index()

    order_col= ['acad_year', 'Date', 'date_active', 'date_c_offer', 'date_u_offer', 'date_accept', 'date_ins_acc', 'date_withdraw', 'date_decline', 'date_reject']
    new_order= order_col + [col for col in data.columns if col not in order_col]
    data=data[new_order]

    data['acad_year_start'] = data['Date'].dt.year.where(data['Date'].dt.month >=9, data['Date'].dt.year - 1)
    data ['day_of_acad_year'] = (
        (data['Date'] - pd.to_datetime((data['acad_year']-1).astype(str) + '-09-01')).dt.days
    )


    start_date = pd.to_datetime((data['acad_year'].min() - 1).astype(str) + '-09-01')

    # mapping from day_of_acad_year to actual date
    data['acad_date'] = start_date + pd.to_timedelta(data['day_of_acad_year'], unit='D')
    
    print(data.head())

    data=data[data['acad_year']>=2021]
    data = data.sort_values(by=['acad_year', 'day_of_acad_year'])

    # data['decline_cumul']=data.groupby('acad_year')['date_decline'].cumsum()
    # data['active_cumul']=data.groupby('acad_year')['date_active'].cumsum()

    
    for col in data.columns[2:10]:
        cumul_sum = data.groupby('acad_year')[col].cumsum()
        total_sum = data.groupby('acad_year')[col].transform('sum')
        data[f'{col}_cumul'] = cumul_sum 
             
    cumul_cols = [col for col in data.columns if col.endswith('_cumul')]

    n = len(cumul_cols)

    print(cumul_cols)
    print (n)

    ncols = 2
    nrows = int(np.ceil(n / ncols))

    fig, axes = plt.subplots(nrows=nrows, ncols=ncols, figsize=(12, 8), sharex=True)
    
    axes= axes.flatten()

    palettes = [
    sns.dark_palette("blue", n_colors=6),
    sns.dark_palette("red", n_colors=6),
    sns.dark_palette("green", n_colors=6),
    sns.dark_palette("purple", n_colors=6),
    sns.dark_palette("orange", n_colors=6),
    sns.dark_palette("yellow", n_colors=6),  
    sns.dark_palette("magenta", n_colors=6),
    sns.dark_palette("deepskyblue", n_colors=6)      
]
    
    # Ensure day_of_acad_year runs from 0 to 365
    data['day_of_acad_year'] = (data['acad_date'] - start_date).dt.days

    # Find the first day of each month within your academic year
    month_starts = pd.date_range(start=start_date, end=start_date + pd.Timedelta(days=365), freq='MS')
   
   

    # Convert to "day_of_acad_year" scale
    tick_days = [(d - start_date).days for d in month_starts]
    tick_labels = [d.strftime('%b') for d in month_starts]

    # Now plot as before
    for ax, col, pal in zip(axes, cumul_cols, palettes):
        sns.lineplot(
            x='day_of_acad_year',
            y=col,
            hue='acad_year',
            data=data,
            ax=ax,
            palette=pal
        )
        ax.set_xlim(0, 365)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.set_ylabel('Count')
        ax.set_xlabel('Month')

       # ax.set_yticks([0, 25,50,75,100])
        ax.set_xticks(tick_days)
        ax.xaxis.grid(True)
        ax.set_xticklabels(tick_labels, rotation=45)

        # for y in [25, 50, 75, 100]:
        #     ax.axhline(y, color='grey', linestyle='--', linewidth=0.8, alpha=0.7)

    axes[0].set_title("Applications per day")
    axes[1].set_title("Conditional Offers per day")
    axes[2].set_title("Unconditional Offers per day")
    axes[3].set_title("Firm Acceptances per day")
    axes[4].set_title("Insurance Acceptances per day")
    axes[5].set_title("Withdrawals per day")
    axes[6].set_title("Declines per day")
    axes[7].set_title("Rejections per day")

    fig.suptitle("Cumulative Counts:")
    fig.tight_layout()
    #plt.show()
    return plt
   

   

    # x=data['Date']
    
    # fig, ax = plt.subplots()

    # for i, col in enumerate(df_ts.columns[0:]):
    #     colour = list(bc.values())[i%len(bc)]
    #     y=data[col].cumsum()
          
    #     ax.plot(x,y, label=col, color=colour)

    # date_form =DateFormatter ('%b %d')
    
    # start_date = datetime.datetime(2023, 9, 1)
    # end_date   = datetime.datetime(2024, 10, 1)
    # ax.set_xlim(start_date, end_date)

    # ax.xaxis.set_major_locator(DayLocator (interval=5))
    # ax.xaxis.set_major_formatter(date_form)
    # ax.legend ()   
   
    # plt.xticks (rotation=45, size= 8)
    # plt.xlabel ("Date")
    # plt.ylabel ("Count")
    # plt.title("Cumulative Count per stage over time")
    # plt.tight_layout()
    # #plt.savefig(r"H:\Plots\Cumul_count.png")
    # plt.show()
    
    

def plot_pc_cumsum(df_ts:DataFrame):
    
   
    data=df_ts.reset_index()
    
    x= data["Date"]

    selected_keys = ['blue', 'green', 'orange', 'pink', 'purple', 'yellow', 'grey']

    bc = {k: BRAND_COLOURS[k] for k in selected_keys}
    
    
    fig, ax = plt.subplots()
    for i, col in enumerate(df_ts.columns[0:]):
        colour = list(bc.values())[i%len(bc)]
        y=data[col].cumsum()/data[col].sum()*100
          
        ax.plot(x,y, label=col, color=colour)

    date_form =DateFormatter ('%b %d')
    
    start_date = datetime.datetime(2023, 9, 1)
    end_date   = datetime.datetime(2024, 10, 1)
    ax.set_xlim(start_date, end_date)

    ax.xaxis.set_major_locator(DayLocator (interval=5))
    ax.xaxis.set_major_formatter(date_form)
    ax.legend()   
   
    plt.xticks (rotation=45, size= 8)
    plt.xlabel ("Date")
    plt.ylabel ("%")
    plt.title("Cumulative Percentage per stage over time")
    plt.tight_layout()
    plt.savefig(r"H:\Plots\Cumul_pc.png")
    plt.show()
    

def scatter_counts_over_time (df_ts:DataFrame):
    data=df_ts.reset_index()
    
    def to_norm_date(d):
        if d.month >= 9: 
            return d.replace(year=2000)
        else:             
            return d.replace(year=2001)
    data["norm_date"] = data["Date"].apply(to_norm_date)
    
    selected_keys = ['blue', 'green', 'orange', 'pink', 'purple', 'yellow', 'grey']

    bc = {k: BRAND_COLOURS[k] for k in selected_keys}
    
    
    fig, ax = plt.subplots(figsize=(12,8))

    #mappings
    columns = data.columns[3:10]
    colours = [list(bc.values())[i % len(bc)] for i in range(len(columns))]
    years = sorted(data['acad_year'].unique())
    markers = ['o', '^', 's', 'd', 'h', 'X', '*','2', 'V', 'p', '.']
    
    for col, col_colour in zip(columns, colours):
        sns.scatterplot(
            data=data,
            x='norm_date',
            y=col,
            color=col_colour,
            style='acad_year',
            markers=markers,
            ax=ax,
            legend=False
        )

    #manually create legend 

    #For colours
    colour_handles=[
        Line2D([0], [0], marker='o', color = 'w',
               markerfacecolor=col_colour, markersize=8, label=col)
               for col, col_colour in zip (columns, colours)
    ]   
    legend1 = ax.legend(
        handles=colour_handles,
        title='Columns',
        loc='upper left',
        frameon=False
    )

    #For markers
    marker_handles=[
        Line2D([0],[0], marker=mk, color='k',
               linestyle='None', markersize=8, label=yr)
        for yr, mk in zip(years, markers)
    ]
    ax.legend(
        handles=marker_handles,
        title='Academic Year',
        loc='upper right',
        frameon=False
    )

    ax.add_artist(legend1)

    date_form =DateFormatter ('%b %d')
    start_date = datetime.datetime(2000, 9, 1)
    end_date   = datetime.datetime(2001, 10, 1)
    ax.set_xlim(start_date, end_date)
    ax.xaxis.set_major_locator(DayLocator (interval=10))
    ax.xaxis.set_major_formatter(date_form)
    ax.set_ylabel("Count")
    ax.set_xlabel("Date")
    ax.tick_params(
        axis="x",
        rotation = 45,
        labelsize=8
    )
    ax.set_yscale('log')
    
       
    #plt.show()


def line_counts_over_time (df_ts:DataFrame):

    data=df_ts.reset_index()
    
    def to_norm_date(d):
        if d.month >= 9: 
            return d.replace(year=2000)
        else:             
            return d.replace(year=2001)
    data["norm_date"] = data["Date"].apply(to_norm_date)
    
    selected_keys = ['blue', 'green', 'orange', 'pink', 'purple', 'yellow', 'grey']

    bc = {k: BRAND_COLOURS[k] for k in selected_keys}
    
    
    fig, ax = plt.subplots(figsize=(12,8))

    #mappings
    columns = data.columns[3:10]
    rename_map = {
        columns[0]: 'Accept',
        columns[1]: 'Unconditional Offer',
        columns[2]: 'Reject',
        columns[3]: 'Conditional Offer',
        columns[4]: 'Decline',
        columns[5]: 'Withdraw',
        columns[6]: 'Insurance Accept'
    }
    data=data.rename(columns=rename_map)
    columns=list(rename_map.values())
    colours = [list(bc.values())[i % len(bc)] for i in range(len(columns))]
    years = sorted(data['acad_year'].unique())
    markers = ['o', '^', 's', 'd', 'h', 'X', '*','2', 'V', 'p', '.']
    
    for col, col_colour in zip(columns, colours):
        sns.lineplot(
            data=data,
            x='norm_date',
            y=col,
            color=col_colour,
            ax=ax,
            #legend=False
        )

    #Legend for colours
    colour_handles=[
        Line2D([0], [0], marker='o', color = 'w',
               markerfacecolor=col_colour, markersize=8, label=col)
               for col, col_colour in zip (columns, colours)
    ]   
    ax.legend(
        handles=colour_handles,
        title='Change to stage:',
        loc='upper left',
        frameon=False
    )


    date_form =DateFormatter ('%b %d')
    start_date = datetime.datetime(2000, 9, 1)
    end_date   = datetime.datetime(2001, 10, 1)
    ax.set_xlim(start_date, end_date)
    ax.xaxis.set_major_locator(DayLocator (interval=10))
    ax.xaxis.set_major_formatter(date_form)
    ax.set_ylabel("Count (log)")
    ax.set_xlabel("Date")
    ax.set_title("Changes of Application Stage per day 2021-2025")
    ax.tick_params(
        axis="x",
        rotation = 45,
        labelsize=8
    )
    ax.set_yscale('log')
    
 
    #plt.savefig(r"H:\Plots\Daily_stage_change.png")
    plt.show()


def line_accepts_over_full_time (df_ts:DataFrame):

    data=df_ts.reset_index()
    
      
    selected_keys = ['blue', 'green', 'orange', 'pink', 'purple', 'yellow', 'grey']

    bc = {k: BRAND_COLOURS[k] for k in selected_keys}
    
    
    fig, ax = plt.subplots(figsize=(16,12))

    #mappings
    columns = data.columns[3:10]
    rename_map = {
        columns[0]: 'Accept',
        columns[1]: 'Unconditional Offer',
        columns[2]: 'Reject',
        columns[3]: 'Conditional Offer',
        columns[4]: 'Decline',
        columns[5]: 'Withdraw',
        columns[6]: 'Insurance Accept'
    }
    data=data.rename(columns=rename_map)
    columns=list(rename_map.values())
    
    years = sorted(data['acad_year'].unique())
    colours = [list(bc.values())[i % len(bc)] for i in range(len(years))]
    #markers = ['o', '^', 's', 'd', 'h', 'X', '*','2', 'V', 'p', '.']
    print(data.head())
    
    sns.lineplot(
        data=data,
        x='Date',
        y='Accept',
        hue='acad_year',
        color=bc,
        ax=ax,
        #legend=False
        )

    # sns.lineplot(
    #     data=data,
    #     x='Date',
    #     y='date_active',
    #     hue='acad_year',
    #     palette= 'Blues',
    #     linestyle =':',
    #     ax=ax,
    #     #legend=False
    #     )
    
    date_form =DateFormatter ('%b')
    start_date = datetime.datetime(2019, 9, 1)
    end_date   = datetime.datetime(2025, 10, 1)
    ax.set_xlim(start_date, end_date)
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(date_form)
    ax.set_yscale('log')
    ax.set_ylabel("Count")
    ax.set_xlabel("Date")
    ax.set_title("Accepts per day 2021-2025")
    ax.tick_params(
        axis="x",
        rotation = 45,
        labelsize=8
    )
    ax.legend()
    
 
    #plt.savefig(r"H:\Plots\Daily_accepts.png")
    plt.show()


def cumul_daily_accepts(df_ts:DataFrame):
    
    data=df_ts.reset_index()
    
    # selected_keys = ['blue', 'green', 'orange', 'pink', 'purple', 'yellow', 'grey']

    # bc = {k: BRAND_COLOURS[k] for k in selected_keys} 

    data = data.sort_values(['acad_year', 'Date'])
    data['offers']=data['date_u_offer']+data['date_c_offer']
    
    data['cumul_accepts'] = data.groupby('acad_year')['date_accept'].cumsum()
    data['cumul_offers'] = data.groupby('acad_year')['offers'].cumsum()
    data['cumul_apps']=data.groupby('acad_year')['date_active'].cumsum()
    
    # reds = sns.color_palette("Reds", as_cmap=True)
    # reds_darker = reds.reversed().reversed()  
    reds_darker = sns.color_palette("Reds", n_colors=7)[1:]

    # purples = sns.color_palette("Purples", as_cmap=True)
    # purples_darker =purples.reversed().reversed()
    purples_darker =sns.color_palette("Purples", n_colors=7)[1:]

    # blues = sns.color_palette("Blues", as_cmap=True)
    # blues_darker = blues.reversed().reversed()  
    blues_darker = sns.color_palette("Blues", n_colors=7)[1:]

    fig, axes = plt.subplots(3,1, figsize=(12,8))

    sns.lineplot(
        data=data,
        x= "Date",
        y='cumul_accepts',
        hue='acad_year',
        palette=reds_darker,
        ax=axes[2]
    )
    sns.lineplot(
        data=data,
        x= "Date",
        y='cumul_offers',
        hue='acad_year',
        palette=purples_darker,
        ax=axes[1]
    )

    
    sns.lineplot(
        data=data,
        x= "Date",
        y='cumul_apps',
        hue='acad_year',
        palette=blues_darker,
        ax=axes[0]
    )

    date_form =DateFormatter ('%b')
    start_date = datetime.datetime(2019, 9, 1)
    end_date   = datetime.datetime(2025, 12, 1)

    for ax in axes:
        ax.set_xlim(start_date, end_date)
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(date_form)
        ax.set_ylabel("Count")
        ax.set_xlabel("Date")
        ax.tick_params(axis="x", rotation = 45,labelsize=8)
        ax.legend(
            bbox_to_anchor=(1.1,1),
            loc='upper right',
            borderaxespad=0.
        )


    axes[2].set_title("Cumulative Accepts 2020-2025")
    axes[1].set_title("Cumulative Offers 2020-2025")
    axes[0].set_title("Cumulative Applications 2020-2025")

    plt.tight_layout(pad=3.0)   
    #plt.savefig(r"H:\Plots\cumul_apps_accepts.png")
    #plt.show()
  


