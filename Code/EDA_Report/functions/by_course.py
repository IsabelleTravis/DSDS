import pandas as pd
from pandas import DataFrame
import matplotlib.pyplot as plt
import seaborn as sns
from pmis.helpers import BrandColours
bc= BrandColours (plt)

def course_tables (df:DataFrame, columns, rename_columns:dict={}, acad_year=2025):

    df=df.reset_index()
    print(f'df: {df.columns}')

    course=df.groupby(['description', 'acad_year'])[['date_application', 'date_reject', 'date_decline','date_c_offer', 'date_u_offer', 
                                                           'date_accept', 'date_ins_acc', 'date_registered']].sum()
  
    
    course_pc= round(course.iloc[:, 1:8].div(course.iloc[:, 0], axis=0)*100, 0)
    
    course_pc_table=course_pc.astype(int).astype(str)+'%'
    course_pc_table=course_pc_table.reset_index()
    course_pc_table=course_pc_table[course_pc_table['acad_year']==acad_year]
    course_pc_table=course_pc_table[columns]
    course_pc_table=course_pc_table.rename(columns=rename_columns)


    #print(f'course tables: {course}')
    print(f'course pc:{course_pc}')

    return course, course_pc, course_pc_table


def course_plots(course:DataFrame, course_pc:DataFrame):


    fig, axes = plt.subplots(3,3, figsize=(14, 8))
    sns.set_palette("tab20")
   
    sns.barplot(data= course_pc,
                 x= 'description',
                 y= 'date_reject',
                 hue= 'description',
                 ax=axes[0,0],
                 legend=False,
                 
                )
    sns.barplot(data= course_pc,
                 x= 'description',
                 y= 'date_decline',
                 hue= 'description',
                 ax=axes[0,1],
                 legend=False,
                 
                )
    
    
    sns.barplot(data= course_pc,
                 x= 'description',
                 y= 'date_c_offer',
                 hue= 'description',
                 ax=axes[0,2],
                 legend=True,
                 
                 
                 )
    
    axes[0,2].legend(loc='lower right', bbox_to_anchor=(0.8, -2.4), ncol=1)
    sns.barplot(data= course_pc,
                 x= 'description',
                 y= 'date_u_offer',
                 hue= 'description',
                 ax=axes[1,0],
                 legend=False,
                                  
                 )
    sns.barplot(data= course_pc,
                 x= 'description',
                 y= 'date_accept',
                 hue= 'description',
                 ax=axes[1,1],
                 legend=False,
                
                 )
    sns.barplot(data= course_pc,
                 x= 'description',
                 y= 'date_ins_acc',
                 hue= 'description',
                 ax=axes[2,0],
                 legend=False,
               
                 )
    sns.barplot(data= course_pc,
                 x= 'description',
                 y= 'date_registered',
                 hue= 'description',
                 ax=axes[2,1],
                 legend=False,
 
                 )
    
    sns.despine()

    for ax in axes.ravel():
        ax.set_ylabel ("% of applications")
        ax.set_xlabel("")
        #ax.set_xticklabels(ax.get_xticklabels(), rotation=90)
        
    fig.delaxes(axes[1,2])
    fig.delaxes(axes[2,2])
 

    for r in range(3):
        for c in range (3):
            axes[r,c].tick_params(labelbottom=False, bottom=False)   
    
    # axes[2,0].tick_params(labelbottom=False, bottom=False)  

    axes[0,0].set_title('Rejections')
    axes[0,1].set_title('Declines')
    axes[0,2].set_title('Conditional Offers')
    axes[1,0].set_title('Unconditional Offers')
    axes[1,1].set_title('Firms')
    axes[2,0].set_title('Insurances')
    axes[2,1].set_title('Registrations')


    plt.tight_layout()
    #plt.show()
    return plt

    