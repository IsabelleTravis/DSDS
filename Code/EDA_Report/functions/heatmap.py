import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from pandas import DataFrame



def heatmap_outcome_by_days_to_offer(df_off:DataFrame):

    df=df_off[['days_to_offer', 'flag']].copy()
    df['days_to_offer']=df['days_to_offer'].astype(int)
    df['days_bin'] = pd.cut(df['days_to_offer'], bins=[0,1, 2,3,4,5,6,7,14,30, 60, 100, 150, 200, 250, 999], labels=['Day 1','Day 2','Day 3', 'Day 4', 'Day 5', 'Day 6', 'Day 7','8-14','15-29','30-59','60-99', '100-149','150-199','200-249','250+'])
    df['days_bin']= df['days_bin'].cat.remove_unused_categories()
    counts= df.groupby(['days_bin', 'flag']).size().unstack(fill_value=0)
    
    #counts=counts.reset_index()
    #print(counts)

    prob_matrix=counts.div(counts.sum(axis=1), axis=0)
    print(prob_matrix)
    prob_matrix = prob_matrix.loc[~(prob_matrix==0).all(axis=1)]
    print(prob_matrix)

    fig, ax = plt.subplots()
    sns.heatmap(prob_matrix, cmap='YlOrBr', annot=True, fmt=".2f")

    ax.set_xlabel('Final Outcome')
    ax.set_ylabel('Days to First Offer')
    ax.set_title('Proportion of Outcomes')

    #plt.savefig("H:\Plots\hm_outcome_by_days_to_offer.png")
    #plt.show()
    return plt