import pandas as py
from pandas import DataFrame
from pmis.helpers import BrandColours, CoverDoc
import numpy as np
from matplotlib import pyplot as plt
bc= BrandColours (plt)
from pmis.helpers.mpl import set_fig_size
from pmis.projects.p2507_applications.ShapeTimeSeries.summary_stats import summary_stats_counts, plots,ss_pc_change, plots_pc_change
from pmis.projects.p2507_applications.ShapeTimeSeries.probabilities import probabilities, plot_tree, likelihoods, likelihood_heatmap, prob_outcomes
from pmis.projects.p2507_applications.ShapeTimeSeries.pathways import group_by_month, group_by_year
from pmis.projects.p2507_applications.ShapeTimeSeries.data_wrangle import application_timeslot, shape_data, days_to_offer, shape_data_aos
from pmis.projects.p2507_applications.ShapeTimeSeries.plots import plot_cumul_pct
from pmis.projects.p2507_applications.ShapeTimeSeries.helpers import pct, tidy_prob_table, weighting
from pmis.projects.p2507_applications.ShapeTimeSeries.by_course import course_tables, course_plots
from pmis.projects.p2507_applications.ShapeTimeSeries.heatmap import heatmap_outcome_by_days_to_offer


def report_body (df:DataFrame, df_ts:DataFrame, doc:CoverDoc):
      df=df

      doc.add_heading('Student Number Prediction')
      doc.add_commentary('intro')

      doc.add_heading('Summary Statistics')

      doc.add_commentary('data_intro_1')

      doc.add_heading('Total Numbers of applications', level =2)


      ss=summary_stats_counts(df)
      print (f'SS: {ss.head()}')
      doc.add_table(ss,
                  'Number of Applications per Stage',
                  col_widths= (8, 1,1,1,1,1,1,1,1,1),
                  rotate_header_height=5
                  )
    
      doc.add_commentary ('pc_apps_note')
      doc.add_commentary('counts_ana', replace_value={"x":ss['Total Applications'].iloc[-2],
                                                      "y":ss['Total Registrations'].iloc[-2],
                                                      "z": ss['Total Registrations'].iloc[-1],
                                                      "xx":pct((ss['Total Declines'].iloc[-2] 
                                                          + ss['Total Withdrawals'].iloc[-2]
                                                          + ss['Total Rejections'].iloc[-2])
                                                          / ss['Total Applications'].iloc[-2]),
                                                      "yy":pct((ss['Total Unconditional Offers'].iloc[-2] 
                                                          + ss['Total Conditional Offers'].iloc[-2])
                                                          / ss['Total Applications'].iloc[-2]),
                                                      "zz":pct((ss['Total Firm Accepts'].iloc[-2]
                                                           + ss['Total Insurance Accepts'].iloc[-2])
                                                           / ss['Total Applications'].iloc[-2]),
                                                      "xxx":pct((ss['Total Firm Accepts'].iloc[-2]
                                                           + ss['Total Insurance Accepts'].iloc[-2])
                                                           / (ss['Total Unconditional Offers'].iloc[-2] 
                                                           + ss['Total Conditional Offers'].iloc[-2]))
                                                      })
    
  
    
      plot=plots(ss)

      doc.add_picture (plot, 'Number of Instances per Year')

      doc.add_commentary('yearly_counts_note')
      doc.add_commentary('yearly_counts_ana')
    
      pc=ss_pc_change(ss)

      plot_pc= plots_pc_change(pc)

      doc.add_picture (plot_pc, 'Yearly percentage change')

      doc.add_commentary ('pc_change_ana')

      ############################################################
      #
      ## Stages by course
      #
      ##########################################################

      doc.add_heading ("Outcome by Course")

      df_aos=shape_data_aos(df)

      course_columns= ['description', 'date_reject','date_decline',	'date_c_offer', 'date_u_offer',	'date_accept', 'date_ins_acc', 'date_registered']
      rename_course ={'description': 'Courses',
                      'date_reject': 'Rejections',
                      'date_decline': 'Declines',
                      'date_c_offer': 'Conditional offers',
                      'date_u_offer': 'Unconditional offers',
                      'date_accept': 'Firm accepts',
                      'date_ins_acc': 'Insurance accepts',
                      'date_registered': 'Registrations'}
      
      course, course_pc, course_pc_table=course_tables(df_aos, course_columns, rename_course, 2025)

      course_pc_table=course_pc_table.reset_index()
      course_pc_table=course_pc_table.drop('index', axis=1)
      
      print(course_pc_table)
      
          
    
      

      course_pc=course_pc.reset_index()
      course_pc=course_pc[course_pc['acad_year']>=2025]
      
      plt=course_plots(course, course_pc)
      doc.add_picture(plt, "Stages as Percentage of applications")

      tab=course_pc_table
      doc.add_commentary('course_ana', replace_value={'x': tab.iloc[2,1],
                                                      'y': tab.iloc[17,1],
                                                      'z': tab.iloc[5,2],
                                                      'a': tab.iloc[2,2],
                                                      'b': tab.iloc[10,3],
                                                      'c': tab.iloc[18,4],
                                                      'd': tab.iloc[18,5],
                                                      'e': tab.iloc[18,7],
                                                      'f': tab.iloc[5,7],
                                                      
            


      })


      doc.add_table(course_pc_table, 
                    'Percentage of applications per stage - 2025',
                    col_widths= (9,1,1,1,1,1,1,1,),
                    rotate_header_height=5
                    )
      doc.add_commentary('course_disc')
      
      doc.add_break()
      ###################################################################

      doc.add_heading('Cumulative percentages per month')

      doc.add_commentary('cumul_pc_ana')
      doc.add_commentary('cumul_pc_ana2')

      df_ts= shape_data(df)
      cumul=plot_cumul_pct(df_ts)

      doc.add_picture(cumul, 'Cumulative percentages')

      

      doc.add_break()
      #############################################################################
      doc.add_heading("Probability of outcomes", level = 1)

      grouped= group_by_year(df)
      

      w_grouped= weighting(grouped)
      
      w_prob=probabilities(w_grouped)
      
      plt = plot_tree (w_prob)
    
      doc.add_picture (plt, 'Probability Tree, 2020-25')
     

      doc.add_commentary ('tree_exp', replace_value= {'x': round(w_prob.con.iloc[0] + w_prob.uncon.iloc[0], 2), 
                                                        'y' : round(w_prob.con.iloc[0], 2),
                                                        'z': round(w_prob.uncon.iloc[0], 2),
                                                        'xx': round(w_prob.con.iloc[0] * w_prob.decline_c.iloc[0],2),
                                                        'zz': round(w_prob.decline_c.iloc[0], 2)
      })
      
     
      #doc.add_break()

      outcomes=prob_outcomes(w_prob)
           
      outcomes=outcomes.iloc[:, 2:]
      outcomes=outcomes.round(3)
      #doc. add_commentary('pathways1', replace_value={'x': round(outcomes. iloc[3, 6], 3),
      
                                                    #  'y': round(outcomes.iloc[7,10], 3),
                                                    #  'z': round(outcomes.iloc[5,10], 3)
                                                    #  }) 
     
      #sankey=sankey_stage(outcomes)
      

      # doc.add_table(outcomes, 
      #               'Outcome probabilities per stage',
      #               col_widths=(12,1,1,1,1,1,1,1,1,1,1))

      prob=probabilities(grouped)
            
      like=likelihoods(prob)
      like.index=like.index.astype(float).astype(int)

      
      reg_columns =['application_will_register', 'con_offer_will_register', 'uncon_offer_will_register', 'app_w_firm_accept_reg', 'app_w_ins_reg']
      rename={'application_will_register': 'All Applications',
              'con_offer_will_register': 'With Conditional',
              'uncon_offer_will_register': 'With Unconditional',
              'app_w_firm_accept_reg': 'With Firm',
              'app_w_ins_reg': 'With Insurance',
              

              }
      reg_table=tidy_prob_table(like, columns=reg_columns, rename_columns=rename, dp=3)

        
      doc.add_table(reg_table, 'Probability of Registration:')

      
      doc.add_commentary('probs1', replace_value={'x': pct(reg_table['All Applications'].mean()),
                                                   "y": pct(reg_table['With Conditional'].mean()),
                                                  "z": pct(reg_table['With Unconditional'].mean()),
                                                  "xx": pct(reg_table['With Firm'].mean()),
                                                  })


      dec_columns =['will_decline_any_offer', 'decline_after_conditional', 
                    'decline_after_con_only', 'decline_after_con_firm', 'decline_after_con_ins',
                    'decline_after_unconditional', 'decline_after_uncon_only',
                     
                     'decline_after_firm', 'decline_after_insurance', ]
      rename_dec={'will_decline_any_offer': "All Applications",
             'decline_after_firm': "After Firm (any offer)",
             'decline_after_insurance': "After Insurance (any offer)",
             'decline_after_conditional': "After Primary Conditional",
             'decline_after_unconditional':"After Primary Unconditional",
             'decline_after_con_only':'Conditional offer only',
             'decline_after_uncon_only':'Unconditional offer only',
             'decline_after_con_firm': 'All Conditional Firm', #includes secondary Uncon
             'decline_after_uncon_firm': 'All Unconditional Firm', # includes secondary con
             'decline_after_con_ins': "All Conditional Insurance",#includes secondary Uncon
             'decline_after_uncon_ins': "All unconditional Insurance", # includes secondary con             
             }
      
      dec_table =tidy_prob_table(like, columns= dec_columns, rename_columns=rename_dec, dp=2)
 
      doc. add_table(dec_table, "Probability of declined offer:")

      doc.add_commentary ('probs2', replace_value= {"x": pct(dec_table['All Applications'].mean()),
                                                    "y" : pct(dec_table['After Primary Conditional'].mean()),
                                                    "z" : pct(dec_table['After Primary Unconditional'].mean()),
                                                    "xx" : pct(dec_table['Conditional offer only'].mean()),
                                                    "yy" : pct(dec_table['Unconditional offer only'].mean()),
                                                    "xxx" : pct(dec_table['After Firm (any offer)'].mean()),
                                                    "yyy" : pct(dec_table['After Insurance (any offer)'].mean()),
                                                    "a":  pct(dec_table['All Conditional Firm'].mean()),
                                                    "b":  pct(like['decline_after_uncon_firm'].mean()),
                                                                                                         
                                                    })

      doc.add_break()

###############################
#
### Probability heatmap by month
#
#####

      doc.add_heading ("Probability of Scenario by Month of Application")

      #doc.add_paragraph ("SEE ATTACHED PNG. LAST MINUTE DATA GLITCH")

      doc.add_commentary ('scenarios1')
      doc.add_commentary ('scenarios2')



      


      data=application_timeslot(df)
      df_by_month=group_by_month(data)
      df_prob=probabilities(df_by_month)
      
      df_likelihood=likelihoods(df_prob)
      plt=likelihood_heatmap(df_likelihood)

      
      doc.add_picture (plt, 'Probability of Scenario')
      #plt.show()


##################################

#
## Outcome by days to offer
#
################

      doc.add_heading("Outcome by days between application and offer")
      df_timeslot=application_timeslot(df)
      df_all=application_timeslot(df)
      print(df_timeslot[['month_name']])

      df_aug=df_timeslot[df_timeslot['month_name']=='August'].copy()
     
      all_days=days_to_offer(df_all)
     
      aug_days=days_to_offer(df_aug)

    
      plt1=heatmap_outcome_by_days_to_offer(all_days)
   
   
      doc.add_picture(plt1, 'Overall probability of outcome by days between application and offer')
      plt5=heatmap_outcome_by_days_to_offer(aug_days)
      doc.add_picture(plt5, 'Outcome by days before offer for applications received in August')

      doc.add_commentary('heatmap1')
      doc.add_commentary('heatmap2')




      doc.add_heading('Key Observations:')
      doc.add_commentary ('KeyObs',
                          style = 'Listing')
      doc.add_commentary ('KeyObs2',
                          style = 'Listing')
      doc.add_commentary ('KeyObs3',
                          style = 'Listing')
      doc.add_commentary ('KeyObs4',
                          style = 'Listing')
      doc.add_commentary ('KeyObs5',
                          style = 'Listing')
      doc.add_commentary ('KeyObs6',
                          style = 'Listing')
      

      doc.add_heading ('Next steps:')
      doc.add_commentary ('NextSteps1', 
                          style='Listing')
      doc.add_commentary ('NextSteps2', 
                          style='Listing')
      doc.add_commentary ('NextSteps3', 
                          style='Listing')
    

     
