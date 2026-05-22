import pandas as pd
from pandas import DataFrame
import seaborn as sns
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import matplotlib.patches as mpatches

import os
os.environ["PATH"] += os.pathsep + r"C:\Users\isabelle.travis\venv\Lib\site-packages\Graphviz-13.1.2-win64\bin"

def probabilities(df:DataFrame):

    grouped=df
    
    ### probabilities

    prob=pd.DataFrame()
    

    ### First Step
    # Conditional Offer
    conditional = grouped["c_only"]+grouped['c_with_u']
    prob['con']=conditional.div(grouped['application'])
  

    #Unconditional offer
    unconditional = grouped["u_only"] + grouped['u_with_c']
    prob["uncon"]=unconditional.div(grouped['application'] )

    #Rej & WD
    prob["reject_only"]= grouped['rej_only'].div(grouped['application'])
    prob["withdraw_only"]= grouped['withdraw_only'].div(grouped['application'])
    
    sum_app=prob[['con','uncon','reject_only','withdraw_only']].sum(axis=1)
  


    ### Second Step
    #Conditional 
    prob['accept_c']=grouped['accept_c'].div(conditional)
    prob['insurance_c']=grouped['insurance_c'].div(conditional)
    prob["decline_c"]=grouped["decline_c"].div(conditional)
    #prob["withdraw_c"]=grouped['withdraw_c'].div(conditional)
    prob["noresponse_c"]=grouped['noresponse_c'].div(conditional)
    sum_c=prob[['accept_c', 'insurance_c','decline_c','noresponse_c']].sum(axis=1)
    #print(grouped[['accept_c', 'insurance_c', 'decline_c','c_only', 'date_c_with_later_u']])
    print(prob[['accept_c', 'insurance_c','decline_c', "noresponse_c"]])
    # print(sum_c)
    #assert sum_c.between(0.98, 1.02).all(), f"One or more rows does not sum to about 1 in sum_c:\n{sum_c[~sum_c.between(0.98, 1.02)]}"
    

    #Unconditional
    prob['accept_u']=grouped['accept_u'].div(unconditional)
    prob['insurance_u']=grouped['insurance_u'].div(unconditional)
    prob["decline_u"]=grouped["decline_u"].div(unconditional)
    #prob["withdraw_u"]=grouped['withdraw_u'].div(unconditional)
    prob["noresponse_u"]=grouped['noresponse_u'].div(unconditional)
    sum_u=prob[['accept_u', 'insurance_u','decline_u', 'noresponse_u']].sum(axis=1)
    # print(grouped[['accept_u', 'insurance_u', 'decline_u','u_only', 'u_with_c']])
    # print(prob[['accept_u', 'insurance_u','decline_u',]])
    #print (sum_u)
    #assert sum_u.between(0.98, 1.02).all(), f"One or more rows does not sum to about 1 in sum_u:\n{sum_u[~sum_u.between(0.98, 1.02)]}"

    ### Third Step
    #Conditional Accept
    prob["offer2_ca"]= np.where(
                        grouped['accept_c']>0,
                        grouped['offer2_c_a'].div(grouped['accept_c']),
                        grouped['offer2_u_a'].div(1)

    )
    




    prob["register_ca"]= grouped["register_c_a"].div(grouped['accept_c'])
    prob["decline_ca"]=grouped['decline_c_a'].div(grouped['accept_c'])
    #prob["withdraw_ca"]=grouped['withdraw_c_a'].div(grouped['accept_c'])
    prob["reject_ca"]=grouped['reject_c_a'].div(grouped['accept_c'])
    prob["noresponse_ca"]=grouped['noresponse_c_a'].div(grouped['accept_c'])
    sum_ca=prob[['offer2_ca','reject_ca', 'decline_ca']].sum(axis=1)
    # print(grouped[['offer2_c_a','reject_c_a','decline_c_a',  'accept_c_all']])
    print(prob[['offer2_ca','reject_ca','decline_ca', 'noresponse_ca']])
    # print(sum_ca)
    #assert sum_ca.between(0.98, 1.02).all(), f"One or more rows does not sum to about 1 in sum_ca:\n{sum_ca[~sum_ca.between(0.98, 1.02)]}"

    #Conditional Insurance
    prob["offer2_ci"]=grouped['offer2_c_i'].div(grouped['insurance_c'])
    prob["reject_ci"]=grouped['reject_c_i'].div(grouped['insurance_c'])
    prob["register_ci"]=grouped['register_c_i'].div(grouped['insurance_c'])
    prob["decline_ci"]=grouped['decline_c_i'].div(grouped['insurance_c'])
    #prob["withdraw_ci"]=grouped['withdraw_c_i'].div(grouped['insurance_c'])
    prob["noresponse_ci"]=grouped['noresponse_c_i'].div(grouped['insurance_c'])
    sum_ci=prob[['offer2_ci','reject_ci','register_ci','decline_ci']].sum(axis=1)
    # print(grouped[['offer2_c_i', 'reject_c_i','register_c_i', 'reject_c_i','decline_c_i','insurance_c']])
    # print(prob[['offer2_ci','register_ci','decline_ci']])
    # print(sum_ci)
    #assert sum_ci.between(0.98, 1.02).all(), f"One or more rows does not sum to about 1 in sum_ci:\n{sum_ci[~sum_ci.between(0.98, 1.02)]}"

    #Unconditional Accept
    prob["offer2_ua"]=grouped['offer2_u_a'].div(grouped['accept_u'])
    prob["register_ua"]=grouped['register_u_a'].div(grouped['accept_u'])
    prob['reject_ua']=grouped['reject_u_a'].div(grouped['accept_u'])
    prob["decline_ua"]=grouped['decline_u_a'].div(grouped['accept_u'])
    #prob["withdraw_ua"]=grouped['withdraw_u_a'].div(grouped['accept_u'])
    prob["noresponse_ua"]=grouped['noresponse_u_a'].div(grouped['accept_u'])
    sum_ua=prob[['offer2_ua','reject_ua','register_ua','decline_ua']].sum(axis=1)
    # print(grouped[['offer2_u_a', 'register_u_a', 'reject_u_a','decline_u_a', 'accept_u']])
    # print(prob[['offer2_ua','reject_ua','register_ua','decline_ua']])
    # print(sum_ua)
    #assert sum_ua.between(0.98, 1.02).all(), f"One or more rows does not sum to about 1 in sum_ua:\n{sum_ua[~sum_ua.between(0.98, 1.02)]}"

    #Unconditional Insurance
    prob["offer2_ui"]=grouped['offer2_u_i'].div(grouped['insurance_u'])
    prob["register_ui"]=grouped['register_u_i'].div(grouped['insurance_u'])
    prob["reject_ui"]=grouped['reject_u_i'].div(grouped['insurance_u'])
    prob["decline_ui"]=grouped['decline_u_i'].div(grouped['insurance_u'])
    #prob["withdraw_ui"]=grouped['withdraw_u_i'].div(grouped['insurance_u'])
    prob["noresponse_ui"]=grouped['noresponse_u_i'].div(grouped['insurance_u'])
    sum_ui=prob[['offer2_ui','register_ui','decline_ui']].sum(axis=1)
    #assert sum_ui.between(0.98, 1.02).all(), f"One or more rows does not sum to about 1 in sum_ui:\n{sum_ui[~sum_ui.between(0.98, 1.02)]}"

    #### Fourth step

    #Conditional Acceptance Unconditional 

    prob["register_cau"]=grouped['register_c_a_u'].div(grouped['offer2_c_a'])
    prob["reject_cau"]=grouped['reject_c_a_u'].div(grouped['offer2_c_a'])
    prob["decline_cau"]=grouped['decline_c_a_u'].div(grouped['offer2_c_a'])
    #prob["withdraw_cau"]=grouped['withdraw_c_a_u'].div(grouped['offer2_c_a'])
    prob["noresponse_cau"]=grouped['noresponse_c_a_u'].div(grouped['offer2_c_a'])

    sum_cau=prob[['register_cau','decline_cau','noresponse_cau']].sum(axis=1)
    # print(grouped[['register_c_a_u', 'decline_c_a_u',  'noresponse_c_a_u', 'offer2_c_a']])
    # print(prob[['register_cau','decline_cau','noresponse_cau']])
    # print(sum_cau)
    #assert sum_cau.between(0.98, 1.02).all(), f"One or more rows does not sum to about 1 in sum_cau:\n{sum_cau[~sum_cau.between(0.98, 1.02)]}"

    #Conditional Insurance Unconditional
    prob["register_ciu"]=grouped['register_c_i_u'].div(grouped['offer2_c_i'])
    prob["reject_ciu"]=grouped['reject_c_i_u'].div(grouped['offer2_c_i'])
    prob["decline_ciu"]=grouped['decline_c_i_u'].div(grouped['offer2_c_i'])
    #prob["withdraw_ciu"]=grouped['withdraw_c_i_u'].div(grouped['offer2_c_i'])
    prob["noresponse_ciu"]=grouped['noresponse_c_i_u'].div(grouped['offer2_c_i'])

    sum_ciu=prob[['register_ciu','decline_ciu','reject_ciu', 'noresponse_ciu']].sum(axis=1)
    #assert sum_ciu.between(0.98, 1.02).all(), f"One or more rows does not sum to about 1 in sum_ciu:\n{sum_ciu[~sum_ciu.between(0.98, 1.02)]}"
    #Unconditional Acceptance conditional 

    prob["register_uac"]=grouped['register_u_a_c'].div(grouped['offer2_u_a'])
    prob["reject_uac"]=grouped['reject_u_a_c'].div(grouped['offer2_u_a'])
    prob["decline_uac"]=grouped['decline_u_a_c'].div(grouped['offer2_u_a'])
    #prob["withdraw_uac"]=grouped['withdraw_u_a_c'].div(grouped['offer2_u_a'])
    prob["noresponse_uac"]=grouped['noresponse_u_a_c'].div(grouped['offer2_u_a'])
    sum_uac=prob[['register_uac','decline_uac','reject_uac', 'noresponse_uac']].sum(axis=1)
    # print(grouped[['register_u_a_c', 'decline_u_a_c', 'noresponse_u_a_c', 'offer2_c_a']])
    # print(prob[['register_uac','decline_uac','noresponse_uac', 'reject_uac']])
    
    #assert sum_uac.between(0.98, 1.02).all(), f"One or more rows does not sum to about 1 in sum_uac:\n{sum_uac[~sum_uac.between(0.98, 1.02)]}"

    #Unconditional Insurance conditional
    np.where(
                        grouped['accept_c']>0,
                        grouped['offer2_c_a'].div(grouped['accept_c']),
                        grouped['offer2_u_a'].div(1)

    )
    prob["register_uic"]=np.where(grouped['offer2_u_i']>0,
                                  grouped['register_u_i_c'].div(grouped['offer2_u_i']),
                                  grouped['register_u_i_c']
                        )
    prob["reject_uic"]=np.where(grouped['offer2_u_i']>0,
                                  grouped['reject_u_i_c'].div(grouped['offer2_u_i']),
                                  grouped['reject_u_i_c']
                        )
    prob["decline_uic"]=np.where(grouped['offer2_u_i']>0,
                                  grouped['decline_u_i_c'].div(grouped['offer2_u_i']),
                                  grouped['decline_u_i_c']
                        )
    
    #prob["withdraw_uic"]=grouped['withdraw_u_i_c'].div(grouped['offer2_u_i'])
    prob["noresponse_uic"]=np.where(grouped['offer2_u_i']>0,
                                    grouped['noresponse_u_i_c'].div(grouped['offer2_u_i']),
                                    grouped['noresponse_u_i_c']
    )
                                                                    
    sum_uic=prob[['register_uic','decline_uic', 'reject_uic', 'noresponse_uic']].sum(axis=1)
    # print(grouped[['register_u_i_c', 'decline_u_i_c',  'noresponse_u_i_c', 'reject_u_i_c', 'offer2_u_i']])
    # print(prob[['register_uic','decline_uic','noresponse_uic', 'reject_uic']])
    #assert sum_uic.between(0.98, 1.02).all(), f"One or more rows does not sum to about 1 in sum_uic:\n{sum_uic[~sum_uic.between(0.98, 1.02)]}"
    
    #print(f'app={sum_app};c= {sum_c}; u={sum_u}; ca={sum_ca};ci={sum_ci}; ua={sum_ua}; ui={sum_ui}; cau={sum_cau}; ciu={sum_ciu}; uac={sum_uac}; uic={sum_uic}')
    
    #grouped.to_csv(r'H:\Reports\grouped.csv')
    #prob.to_csv(r'H:\Reports\probs.csv')
    return prob

def plot_tree (df:DataFrame):

    pathway=df

    tree=nx.DiGraph()

    
    #Root
    tree.add_node("Application")

   
    # First branch
    tree.add_edge("Application", "Conditional_Offer", prob=round(pathway.con.mean(), 2))            
    tree.add_edge("Application", "Unconditional_Offer", prob=round(pathway.uncon.mean(), 2))
    tree.add_edge("Application", "Rejected", prob= round(pathway.reject_only.mean(),2))
    tree.add_edge("Application", "WithdrawalNO", prob= round(pathway.withdraw_only.mean(), 2))
   

    # # Second branch

    tree.add_edge("Conditional_Offer", "C_Accept", prob=round(pathway.accept_c.mean(), 2))
    tree.add_edge("Conditional_Offer", "C_Insurance", prob=round(pathway.insurance_c.mean(), 2))
    tree.add_edge("Conditional_Offer", "C_Decline", prob=round(pathway.decline_c.mean(), 2))
    #tree.add_edge("Conditional_Offer", "C_Withdraw", prob=round(pathway.withdraw_c.mean(), 2))
    tree.add_edge("Conditional_Offer", "C_Unknown", prob=round(pathway.noresponse_c.mean(), 2))

    tree.add_edge("Unconditional_Offer", "U_Accept", prob=round(pathway.accept_u.mean(), 2))
    tree.add_edge("Unconditional_Offer", "U_Insurance", prob=round(pathway.insurance_u.mean(), 2))
    tree.add_edge("Unconditional_Offer", "U_Decline", prob=round(pathway.decline_u.mean(), 2))
    #tree.add_edge("Unconditional_Offer", "U_Withdraw", prob=round(pathway.withdraw_u.mean(), 2))
    tree.add_edge("Unconditional_Offer", "U_Unknown", prob=round(pathway.noresponse_u.mean(), 2))

    # # Third Branch
    tree.add_edge("C_Accept","Secondary_unconditional1", prob=round(pathway.offer2_ca.mean(), 2))
    #tree.add_edge ("C_Accept", "Registered_CA", prob=round(pathway.register_ca.mean(), 2))
    tree.add_edge ("C_Accept", "Rejected_CA", prob=round(pathway.reject_ca.mean(), 2))
    tree.add_edge("C_Accept","CA_Declined", prob=round(pathway.decline_ca.mean(), 2))
    #tree.add_edge("C_Accept", "CA_Withdrawn", prob=round(pathway.withdraw_ca.mean(), 2))
    tree.add_edge("C_Accept", "CA_Unknown", prob=round(pathway.noresponse_ca.mean(), 2))
        
    tree.add_edge("C_Insurance","Secondary_unconditional2", prob=round(pathway.offer2_ci.mean(), 2))
    #tree.add_edge ("C_Insurance", "Registered_CI", prob=round(pathway.register_ci.mean(), 2))
    tree.add_edge ("C_Insurance", "Rejected_CI", prob=round(pathway.reject_ci.mean(), 2))
    tree.add_edge("C_Insurance","Cins_Declined", prob=round(pathway.decline_ci.mean(), 2))
    #tree.add_edge("C_Insurance", "Cins_Withdrawn", prob=round(pathway.withdraw_ci.mean(), 2))
    tree.add_edge("C_Insurance", "Cins_Unknown", prob=round(pathway.noresponse_ci.mean(), 2))
    
    tree.add_edge("U_Accept", "Secondary_conditional1", prob=round(pathway.offer2_ua.mean(), 2))
    tree.add_edge("U_Accept","Registered_UA", prob=round(pathway.register_ua.mean(), 2))
    tree.add_edge ("U_Accept", "Rejected_UA", prob=round(pathway.reject_ua.mean(), 2))
    tree.add_edge("U_Accept","UA_Declined", prob=round(pathway.decline_ua.mean(), 2))
    #tree.add_edge("U_Accept","UA_Withdrawn", prob=round(pathway.withdraw_ua.mean(), 2))
    tree.add_edge("U_Accept", "UA_Unknown", prob=round(pathway.noresponse_ua.mean(), 2))
   
    tree.add_edge("U_Insurance", "Secondary_conditional2", prob=round(pathway.offer2_ui.mean(), 2))
    tree.add_edge("U_Insurance","Registered_UI", prob=round(pathway.register_ui.mean(), 2))
    tree.add_edge ("U_Insurance", "Rejected_UI", prob=round(pathway.reject_ui.mean(), 2))
    tree.add_edge("U_Insurance","Uins_Declined", prob=round(pathway.decline_ui.mean(), 2))
    #tree.add_edge("U_Insurance","Uins_Withdrawn", prob=round(pathway.withdraw_ui.mean(), 2))
    tree.add_edge("U_Insurance", "Uins_Unknown", prob=round(pathway.noresponse_ca.mean(), 2))

    ## Fourth Branch

    tree.add_edge ("Secondary_unconditional1", "Registered_CUA", prob=round(pathway.register_cau.mean(), 2))
    #tree.add_edge ("Secondary_unconditional1", "Reject_CUA", prob=round(pathway.reject_cau.mean(), 2))
    tree.add_edge ("Secondary_unconditional1", "Decline_CUA", prob=round(pathway.decline_cau.mean(), 2))
    #tree.add_edge ("Secondary_unconditional1", "Withdraw_CUA", prob=round(pathway.withdraw_cau.mean(), 2))
    tree.add_edge ("Secondary_unconditional1", "Unknown_CUA", prob=round(pathway.noresponse_cau.mean(), 2))

    tree.add_edge ("Secondary_unconditional2", "Registered_CUI", prob=round(pathway.register_ciu.mean(), 2))
    #tree.add_edge ("Secondary_unconditional2", "Reject_CUI", prob=round(pathway.reject_ciu.mean(), 2))
    tree.add_edge ("Secondary_unconditional2", "Decline_CUI", prob=round(pathway.decline_ciu.mean(), 2))
    #tree.add_edge ("Secondary_unconditional2", "Withdraw_CUI", prob=round(pathway.withdraw_ciu.mean(), 2))
    tree.add_edge ("Secondary_unconditional2", "Unknown_CUI", prob=round(pathway.noresponse_ciu.mean(), 2))

    tree.add_edge ("Secondary_conditional1", "Registered_UCA", prob=round(pathway.register_uac.mean(), 2))
    #tree.add_edge ("Secondary_conditional1", "Reject_UCA", prob=round(pathway.reject_uac.mean(), 2))
    tree.add_edge ("Secondary_conditional1", "Decline_UCA", prob=round(pathway.decline_uac.mean(), 2))
   # tree.add_edge ("Secondary_conditional1", "Withdraw_UCA", prob=round(pathway.withdraw_uac.mean(), 2))
    tree.add_edge ("Secondary_conditional1", "Unknown_UCA", prob=round(pathway.noresponse_uac.mean(), 2))

    tree.add_edge ("Secondary_conditional2", "Registered_UCI", prob=round(pathway.register_uic.mean(), 2))
    #tree.add_edge ("Secondary_conditional2", "Reject_UCI", prob=round(pathway.reject_uic.mean(), 2))
    tree.add_edge ("Secondary_conditional2", "Decline_UCI", prob=round(pathway.decline_uic.mean(), 2))
    #tree.add_edge ("Secondary_conditional2", "Withdraw_UCI", prob=round(pathway.withdraw_uic.mean(), 2))
    tree.add_edge ("Secondary_conditional2", "Unknown_UCI", prob=round(pathway.noresponse_uic.mean(), 2))

    # #layout
    plt.figure(figsize=(14, 10
                        )) 
    pos=nx.nx_pydot.graphviz_layout(tree, prog="dot")

    # Draw
    def get_node_colour (node_name):
        name = node_name.lower()
        if "registered" in name:
            return "palegreen"
        elif "rejected" in name:
            return "darkorange"
        elif "unknown" in name:
            return "silver"
        elif any (keyword in name for keyword in ["withdraw", "decline"]):
            return "tomato"
        else:
            return "wheat"

    node_colours = [get_node_colour(node) for node in tree.nodes()]

    nx.draw (tree, pos, with_labels=False, node_size=1000, node_color=node_colours, font_size=8 )
    edge_labels = nx.get_edge_attributes(tree, 'prob')

   

    custom_labels = {
        "Application" :"App",
        "Conditional_Offer" : "C",
        "Unconditional_Offer" : "U",
        "Rejected" : "Rej",
        "WithdrawalNO" :"W",

        "C_Accept": "F",
        "C_Insurance" :"I",
        "C_Decline": "D",
        #"C_Withdraw": "W",
        "C_Unknown": "NR",
      
        "U_Accept" :"F",
        "U_Insurance": "I",
        "U_Decline": "D",
        #"U_Withdraw": "Withdraw",
        "U_Unknown": "NR",

        "Secondary_unconditional1" : "U",
        #"Registered_CA":"Reg",
        "Rejected_CA": "Rej",
        "CA_Declined": "D",
        #"CA_Withdrawn": "W",
        "CA_Unknown": "NR",
        
        "Secondary_unconditional2": "U",
        "Rejected_CI": "Rej",
        "Cins_Declined": "D",
        #"Cins_Withdrawn": "Withdrawn",
        #"Registered_CI":"Registered",
        "Cins_Unknown" : "NR",

        "Secondary_conditional1": "C",
        "Registered_UA": "Reg",
        "UA_Declined":"D",
        #"UA_Withdrawn": "Withdrawn",
        "Rejected_UA":"Rej",
        "UA_Unknown": "NR",
             
        "Secondary_conditional2": "C",
        "Registered_UI": "Reg",
        "Uins_Declined": "D",
        #"Uins_Withdrawn": "Withdrawn",
        "Rejected_UI":"Rej",
        "Uins_Unknown": "NR",

        "Registered_CUA": "Reg",
        #"Withdraw_CUA": "Withdrawn",
        "Decline_CUA": "D",
        "Unknown_CUA": "NR",

        "Registered_CUI": "Reg",
        #"Withdraw_CUI": "Withdrawn",
        "Decline_CUI": "D",
        "Unknown_CUI": "NR",

        "Registered_UCA": "Reg",
        #"Withdraw_UCA": "Withdrawn",
        "Decline_UCA": "D",
        "Unknown_UCA": "NR",

        "Registered_UCI": "Reg",
        #"Withdraw_UCI": "Withdrawn",
        "Decline_UCI": "D",
        "Unknown_UCI": "NR"
    }

    node_code={
        "App"   : "Application",
        "C"     : "Conditional Offer",
        "U"     : "Unconditional Offer",
        "F"     : "Firm Acceptance",
        "I"     : "Insurance Acceptance",
        "Reg"   : "Registered",
        "D"     : "Decline",
        "W"     : "Withdrawn",
        "Rej"   : "Rejected",
        "NR"    : "No response",
    }
        

    node_colour={
        "App" :"wheat",
        "C" : "wheat",
        "U" : "wheat",
        "Rej" : "darkorange",
        "W" :"tomato",
        "F": "wheat",
        "I" :"wheat",
        "D": "tomato",
        "NR": "silver",
        "Reg":"palegreen"
    }

    nx.draw_networkx_edge_labels(tree, pos, edge_labels=edge_labels)
    nx.draw_networkx_labels(tree, pos, labels=custom_labels)
    patches= [
        mpatches.Patch(color=node_colour[k], label=f"{k}: {v}") 
        for k, v in node_code.items()]
    plt.legend(
        handles= patches,
        loc='upper left',
        title="Node Key",
        frameon= True,
        fontsize =9,
        title_fontsize=10
    )

    plt.title("Probability Tree Diagram")
    plt.axis('off')
    #plt.show()
    #plt.savefig (r"H:/Plots/prob_tree.png", format="png", dpi=300)

    return plt



def prob_outcomes(df:DataFrame):
    
    outcomes=pd.DataFrame()
    
    df = df.fillna(0)

    #pathway helpers

    conditional_accept= df['con']*df['accept_c']
    unconditional_accept =df['uncon']*df['accept_u']
    conditional_insurance=df['con']*df['insurance_c']
    unconditional_insurance= df['uncon']*df['insurance_u']

    unconditional_after_firm= conditional_accept*df['offer2_ca']
    unconditional_after_insurance= conditional_insurance*df['offer2_ci']
    conditional_after_firm = unconditional_accept*df['offer2_ua']
    conditional_after_insurance =unconditional_insurance*df['offer2_ui']

    # outcomes
    #print(list(df.columns))

    stage1 = pd.DataFrame({
        'Code':['Pre'],
        'Stage':[1],
        'Pathway': ['Application'],
        'Conditional':df['con'],
        'Unconditional':df['uncon'],
        'Firm':None,
        'Insurance':None,
        'Further Offer':None,
        'Rejected':df['reject_only'],
        'Withdraw':df['withdraw_only'],
        'Declined':None,
        'No Response':None,
        'Registration':None,
        })
  
      

    stage2_con= pd.DataFrame({
        'Code': ['con'],
        'Stage' : [2],
        'Pathway': ['Conditional'],
        'Conditional': [None],
        'Unconditional': [None] ,
        'Rejected': [None] ,
        'Withdraw': [None],
        'Firm': conditional_accept,
        'Insurance': conditional_insurance,
        'Declined': df['con']*df['decline_c'],
        'No Response' : df['con']*df['noresponse_c'],
        'Further Offer' : [None],
        'Registration': [None],
    })
    
    stage2_uncon= pd.DataFrame({
        'Code': ['uncon'],
        'Stage' : [2],
        'Pathway': ['Unconditional'],
        'Conditional': [None],
        'Unconditional': [None] ,
        'Rejected': [None] ,
        'Withdraw': [None],
        'Firm': unconditional_accept,
        'Insurance': unconditional_insurance,
        'Declined': df['uncon']*df['decline_u'],
        'No Response' : df['uncon']*df['noresponse_u'],
        'Further Offer' : [None],
        'Registration': [None],
 
    })

    stage3_ca= pd.DataFrame({
        'Code': ['ca'],
        'Stage' : [3],
        'Pathway': ['Conditional-Firm'],
        'Conditional': [None],
        'Unconditional': [None] ,
        'Rejected': conditional_accept*df['reject_ca'] ,
        'Withdraw': [None],
        'Firm': [None],
        'Insurance': [None],
        'Declined': conditional_accept*df['decline_ca'],
        'No Response' : conditional_accept*df['noresponse_ca'],
        'Further Offer' : conditional_accept * df['offer2_ca'],
        'Registration': [None],
 

    })
    stage3_ci= pd.DataFrame({
        'Code': ['ci'],
        'Stage' : [3],
        'Pathway': ['Conditional-Insurance'],
        'Conditional': [None],
        'Unconditional': [None] ,
        'Rejected': conditional_insurance*df['reject_ci'] ,
        'Withdraw': [None],

        'Firm': [None],
        'Insurance': [None],
        'Declined': conditional_insurance*df['decline_ci'],
        'No Response' : conditional_insurance*df['noresponse_ci'],
        'Further Offer' : conditional_insurance * df['offer2_ci'],
        'Registration': [None],


    })
    stage3_ua= pd.DataFrame({
        'Code': ['ua'],
        'Stage' : [3],
        'Pathway': ['Unconditional-Firm'],
        'Conditional': [None],
        'Unconditional': [None] ,
        'Rejected': unconditional_accept*df['reject_ua'] ,
        'Withdraw': [None],
        'Firm': [None],
        'Insurance': [None],
        'Declined': unconditional_accept*df['decline_ua'],
        'No Response' : unconditional_accept*df['noresponse_ua'],
        'Further Offer' : unconditional_accept * df['offer2_ua'],
        'Registration': unconditional_accept * df['register_ua'],
        

    })
    stage3_ui= pd.DataFrame({
            'Code': ['ui'],
            'Stage' : [3],
            'Pathway': ['Unconditional-Insurance'],
            'Conditional': [None],
            'Unconditional': [None] ,
            'Rejected': unconditional_insurance*df['reject_ui'] ,
            'Withdraw': [None],
            'Firm': [None],
            'Insurance': [None],
            'Declined': unconditional_insurance*df['decline_ui'],
            'No Response' : unconditional_insurance*df['noresponse_ui'],
            'Further Offer' : unconditional_insurance * df['offer2_ui'],
            'Registration': unconditional_insurance * df['register_ui'],
        })
    stage4_cau= pd.DataFrame({
        'Code': ['cau'],
        'Stage' : [4],
        'Pathway': ['Conditional-Firm-Unconditional'],
        'Conditional': [None],
        'Unconditional': [None] ,
        'Rejected': [None],
        'Withdraw': [None],
        'Firm': [None],
        'Insurance': [None],
        'Declined': unconditional_after_firm*df['decline_cau'],
        'No Response' : unconditional_after_firm*df['noresponse_cau'],
        'Further Offer' : [None],
        'Registration': unconditional_after_firm *df['register_cau'],


    })
    stage4_ciu= pd.DataFrame({
        'Code': ['ciu'],
        'Stage' : [4],
        'Pathway': ['Conditional-Insurance-Unconditional'],
        'Conditional': [None],
        'Unconditional': [None] ,
        'Rejected': [None] ,
        'Withdraw': [None],
        'Firm': [None],
        'Insurance': [None],
        'Declined': unconditional_after_insurance*df['decline_ciu'],
        'No Response' : unconditional_after_insurance*df['noresponse_ciu'],
        'Further Offer' :[None],
        'Registration': unconditional_after_insurance *df['register_ciu'],
    })

    stage4_uac= pd.DataFrame({
        'Code': ['uac'],
        'Stage' : [4],
        'Pathway': ['Unconditional-Firm-Conditional'],
        'Conditional': [None],
        'Unconditional': [None] ,
        'Rejected': [None] ,
        'Withdraw': [None],
        'Firm': [None],
        'Insurance': [None],
        'Declined': conditional_after_firm*df['decline_uac'],
        'No Response' : conditional_after_firm*df['noresponse_uac'],
        'Further Offer' : [None],
        'Registration': conditional_after_firm*df['register_uac'],

    })
    stage4_uic= pd.DataFrame({
            'Code': ['uic'],
            'Stage' : [4],
            'Pathway':['Unconditional-Insurance-Conditional'],
            'Conditional': [None],
            'Unconditional': [None] ,
            'Rejected': conditional_after_insurance*df['decline_ui'],
            'Withdraw': [None],
            'Firm': [None],
            'Insurance': [None],
            'Declined': conditional_after_insurance*df['decline_uic'],
            'No Response' : conditional_after_insurance*df['noresponse_uic'],
            'Further Offer' : [None],
            'Registration': conditional_after_insurance *df['register_uic'],

        })

    outcomes = pd.concat([stage1, stage2_con, stage2_uncon, stage3_ca, stage3_ci, stage3_ua, stage3_ui, stage4_cau, stage4_ciu, stage4_uac, stage4_uic], ignore_index=True)
    print(f'outcomes :{outcomes}')
    #outcomes.to_csv(r'H:\Reports\outcomes_table2.csv')
    return outcomes


def likelihoods (df:DataFrame):

    df=df.fillna(0)
    
    results=[]
    
    for idx, row in df.iterrows():

        likelihoods={}

        conditional_accept= row['con']*row['accept_c']
        unconditional_accept =row['uncon']*row['accept_u']
        conditional_insurance=row['con']*row['insurance_c']
        unconditional_insurance= row['uncon']*row['insurance_u']

        unconditional_after_firm= conditional_accept*row['offer2_ca']
        unconditional_after_insurance= conditional_insurance*row['offer2_ci']
        conditional_after_firm = unconditional_accept*row['offer2_ua']
        conditional_after_insurance =unconditional_insurance*row['offer2_ui']

        likelihoods['application_will_register']= (conditional_accept*row['offer2_ca']*row['register_cau']
                                    )+(conditional_insurance*row['offer2_ci']*row['register_ciu']
                                    )+(unconditional_accept* row['offer2_ua']*row['register_uac']
                                    )+(unconditional_accept* row['register_ua']
                                    )+(unconditional_insurance* row['offer2_ui']*row['register_uic']
                                    )+(unconditional_insurance* row['register_ui']
                                    )
        
        likelihoods['con_offer_will_register']= (row['accept_c']*row["offer2_ca"]*row['register_cau']) + (row['insurance_c']*row["offer2_ci"]*row['register_ciu'])
        
    
        likelihoods['uncon_offer_will_register']= (row['accept_u']*row["offer2_ua"]*row['register_uac']
                                    ) + (row['accept_u']*row['register_ua']
                                    )+ (row['insurance_u'] * row['offer2_ui']*row['register_uic']
                                    ) + (row['insurance_u']* row['register_ui'])

    # (row['insurance_u']*row["offer2_ui"]*row['register_uic'])

        likelihoods['app_w_firm_accept_reg']= (conditional_accept*row['offer2_ca']*row['register_cau']                                
                                    )+(unconditional_accept* row['offer2_ua']*row['register_uac']
                                    )+(unconditional_accept* row['register_ua']
                                    )
        likelihoods['app_w_ins_reg'] = (conditional_insurance*row['offer2_ci']*row['register_ciu']
                                    )+(unconditional_insurance* row['offer2_ui']*row['register_uic']
                                    )+(unconditional_insurance* row['register_ui']
                                    )

        likelihoods['any_accept']=conditional_accept+ conditional_insurance + unconditional_accept+ unconditional_insurance
        #likelihoods['firm_accept_offer'] =conditional_accept+unconditional_accept
        # likelihoods['firm_accept_con'] = conditional_accept
        # likelihoods['insurance_con'] =conditional_insurance
        # likelihoods['firm_accept_uncon'] = unconditional_accept
        # likelihoods['insurance_uncon'] =unconditional_insurance


        likelihoods['con_gets_firm']= row['accept_c']
        likelihoods['con_gets_ins'] = row['insurance_c']
        likelihoods['uncon_gets_firm']=row['accept_u']
        likelihoods['uncon_gets_ins'] =row['insurance_u']


        likelihoods['will_decline_any_offer'] = (row['con']*row['decline_c']
                                        )+ (conditional_accept*row['decline_ca']
                                        )+ (unconditional_after_firm*row['decline_cau']
                                        )+ (conditional_insurance * row['decline_ci']
                                        )+ (unconditional_after_insurance * row['decline_ciu']
                                        )+ (row['uncon']*row['decline_u']
                                        )+ (unconditional_accept*row['decline_ua']
                                        )+ (conditional_after_firm * row['decline_uac']
                                        )+ (unconditional_insurance * row['decline_ui']
                                        )+ (conditional_after_insurance* row['decline_uic'])
        

        likelihoods['decline_after_firm'] = (conditional_accept + row['decline_ca']
                                    ) + (conditional_accept* row['offer2_ca']*row['decline_cau']
                                    ) + (unconditional_accept * row['decline_ua']
                                    ) + (unconditional_accept * row['offer2_ua']*row['decline_uac']
                                    ) 
        likelihoods['decline_after_insurance'] = (conditional_insurance + row['decline_ci']
                                    ) + (conditional_insurance * row['offer2_ci']*row['decline_ciu']
                                    ) + (unconditional_insurance * row['decline_ui']
                                    ) + (unconditional_insurance * row['offer2_ui']*row['decline_uic']
                                    ) 
        likelihoods['decline_after_conditional'] = (row['con']*row['decline_c']
                                        )+ (conditional_accept*row['decline_ca']
                                        )+ (unconditional_after_firm*row['decline_cau']
                                        )+ (conditional_insurance * row['decline_ci']
                                        )+ (unconditional_after_insurance * row['decline_ciu'])
        likelihoods['decline_after_con_only'] = (row['con']*row['decline_c'])
                                        
        likelihoods['decline_after_con_firm'] = (conditional_accept*row['decline_ca']
                                        )+ (unconditional_after_firm*row['decline_cau']
                                        )
        likelihoods['decline_after_con_ins'] = (conditional_insurance * row['decline_ci']
                                        )+ (unconditional_after_insurance * row['decline_ciu'])
        
        likelihoods['decline_after_unconditional'] =   (row['uncon']*row['decline_u']
                                        )+ (unconditional_accept*row['decline_ua']
                                        )+ (conditional_after_firm * row['decline_uac']
                                        )+ (unconditional_insurance * row['decline_ui']
                                        )+ (conditional_after_insurance* row['decline_uic'])
        
        likelihoods['decline_after_uncon_only'] = (row['uncon']*row['decline_u'])
                                        
        likelihoods['decline_after_uncon_firm'] = (unconditional_accept*row['decline_ua']
                                        )+ (conditional_after_firm * row['decline_uac']
                                        )
        likelihoods['decline_after_uncon_ins'] = (unconditional_insurance * row['decline_ui']
                                        )+ (conditional_after_insurance* row['decline_uic'])
        
        likelihoods['reject_any'] = row["reject_only"]+ (conditional_accept * row['reject_ca']
                                            )+(conditional_insurance * row['reject_ci']
                                            )+ (unconditional_accept * row['reject_ua']
                                            )+ (unconditional_insurance * row['reject_ui'])

        likelihoods['no_response'] = (row['con'] * row['noresponse_c']
                    )+ (conditional_accept * row['noresponse_ca']
                    )+ (unconditional_after_firm * row['noresponse_cau']
                    )+ (conditional_insurance * row['noresponse_ci']
                    )+ (unconditional_after_insurance * row['noresponse_ciu']
                    )+ (row['uncon'] * row['noresponse_u']
                    )+ (unconditional_accept * row['noresponse_ua']
                    )+ (conditional_after_firm * row['noresponse_uac']
                    )+ (unconditional_insurance * row['noresponse_ui']
                    )+ (conditional_after_insurance *row['noresponse_uic'])
        results.append(likelihoods)  

    likelihoods_df= pd.DataFrame(results, index=df.index)

    #numeric_cols=likelihoods_df.columns[0:]
    
    print(f'like_table: {likelihoods_df}')
    return likelihoods_df
        

def likelihood_heatmap (df):

# Sort the DataFrame

    month_order = ['October', 'November', 'December','January', 'February', 'March', 'April', 'May', 'June',
               'July', 'August', 'September']
    
   # print(list(outcomes.columns))
    outcomes=df.reset_index()
    outcomes['month_name'] = pd.Categorical(outcomes['month_name'], categories=month_order, ordered=True)
    outcomes = outcomes.sort_values('month_name')
    outcomes=outcomes.set_index('month_name')

    outcomes=outcomes[['application_will_register',
                              'con_offer_will_register',
                              'uncon_offer_will_register',
                              'app_w_firm_accept_reg',
                              'app_w_ins_reg',
                              'any_accept',
                              'con_gets_firm',
                              'con_gets_ins',
                              'uncon_gets_firm',
                              'uncon_gets_ins',
                              'will_decline_any_offer',
                              'decline_after_firm',
                              'decline_after_insurance',
                              'decline_after_conditional',
                              'decline_after_unconditional',
                              'reject_any',
                              'no_response']]

    outcome_piv=outcomes.T
    outcome_piv.rename(index={'application_will_register': 'Application results in registration',
                              'con_offer_will_register': 'Application with con offer results in registration',
                              'uncon_offer_will_register': 'Application with uncon offer results in registration',
                              'app_w_firm_accept_reg': 'Application with firm accept results in registration',
                              'app_w_ins_reg': 'Application with insurance accept results in registration',
                              'any_accept': 'Application gets positive response to offer',
                              'con_gets_firm': 'Conditional offer receives firm accept',
                              'con_gets_ins': 'Conditional offer receives insurance accept',
                              'uncon_gets_firm': 'Unconditional offer receives firm accept',
                              'uncon_gets_ins': 'Unconditional offer receives insurance accept',
                              'will_decline_any_offer': 'Application declined after offer (at any stage)',
                              'decline_after_firm': 'Application declined after firm accept (any offer)',
                              'decline_after_insurance':'Application declined after insurance accept (any offer)',
                              'decline_after_conditional': 'Application declined after conditional offer (any and no acceptance)',
                              'decline_after_unconditional': 'Application declined after unconditional offer (any and no acceptance)',
                              'reject_any': 'Application rejected at any stage',
                              'no_response': 'No response at any stage'                              
                              }, inplace=True)

    outcome_hm=outcome_piv
    # outcome_piv['Group']= ['Registration','Registration','Registration','Registration','Registration', 'Positive response to offer','Positive response to offer','Positive response to offer','Positive response to offer','Positive response to offer', 'Declined','Declined','Declined','Declined','Declined', 'Other', 'Other']
    # print(outcome_piv.index)
    # outcome_piv.index=pd.MultiIndex.from_arrays([
    #     outcome_piv["Group"].values,
    #     outcome_piv.index
    # ], names= ['Group', 'Detail'])
    # outcome_piv.drop(columns="Group", inplace=True)
   
    # print(outcome_piv)
    # print(outcome_piv.index)

    fig, ax = plt.subplots(figsize=(14,14))
    ax= sns.heatmap(outcome_hm, cmap='RdPu', annot=True, fmt=".2f")

    # for text in ax.texts:
    #     text.set_text(f"{float(text.get_text())*100:.0f}%")

    ax.hlines(5, *ax.get_xlim(), colors="black", linewidth=3)
    ax.hlines(10, *ax.get_xlim(), colors="black", linewidth=3)
    ax.hlines(15, *ax.get_xlim(), colors="black", linewidth=3)

    ax.set_xlabel('Month of Application', size=14)
    ax.set_ylabel('Probability that:', size = 14)
    ax.tick_params(axis='y', labelsize=14)
    ax.tick_params(axis='x', labelsize=14, rotation=90)
    ax.set_title('Probability of scenario')

    plt.tight_layout()
    return plt


