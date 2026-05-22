from pandas import DataFrame, to_datetime, DatetimeIndex
import logging 
import pandas as pd
from pmis.etl.extract.target_connect import get_table
from pandas.errors import EmptyDataError
import logging 
from pmis import Config
from pmis.etl.transform.temporal import series_date_to_acad_year
from pmis.abbr import * 

def transform_opportunities (df_opps:DataFrame, config:Config)-> dict:

    """ 
    Transforming TC opportunity data to create consistent variable naming, filling missing values and separating out multiple values listed in one cell.

    Parameters
    ----------
    df_opps : DataFrame
        DataFrame containing opportunity data extracted from TC using get_opportunities function.
    config : Config
        PMIS Config object containing configuration settings.

    Returns
    -------
    dict
        Dictionary containing the transformed opportunity DataFrame (key: 'df_opps')
    """

    if df_opps.empty:
        logging.warning("Incoming DataFrame (Opportunities) empty")
        return None
    
    
    # opportunity column: filling missing values (from placement table) based on scheme name and title where possible.
    mask1 = (
        df_opps['placement_record_id'].notna() &
        df_opps['opportunity'].isna() &
        (df_opps['scheme_name'].str.strip()=='Funded Studio Spaces')
    )

    df_opps.loc[mask1, 'opportunity'] = (
    'Awards, Competitions and Projects,Funding, Scholarships and Bursaries,LAU exclusive opportunities,Residencies and studio spaces,Training, short courses and mentoring'
       )

    mask2 = (
        df_opps['placement_record_id'].notna() &
        df_opps['opportunity'].isna() &
        (
            (df_opps['scheme_name'].str.strip()=='Level 5 Job Application Exercise')|
            (df_opps['scheme_name'].str.strip()=='LAU Funding')
        )
    )

    df_opps.loc[mask2, 'opportunity'] = (
        'LAU exclusive opportunities'
    )

    mask3 = (
        df_opps['placement_record_id'].notna() &
        df_opps['opportunity'].isna() &
        (df_opps['scheme_name'].str.strip()=='Creatives in Residence')
    )

    df_opps.loc[mask3, 'opportunity'] = (
        'Residencies and studio spaces'
    )

    mask4 = (
        df_opps['placement_record_id'].notna() &
        df_opps['opportunity'].isna() &
        (df_opps['scheme_name'].str.strip()=='Full-time Jobs')
    )

    df_opps.loc[mask4, 'opportunity'] = (
        'Full-time'
    )
    mask5 = (
        df_opps['placement_record_id'].notna() &
        df_opps['opportunity'].isna() &
        (df_opps['scheme_name'].str.strip()=='Part-time Jobs')
    )

    df_opps.loc[mask5, 'opportunity'] = (
        'Part-time and casual'
    )
    mask6 = (
        df_opps['placement_record_id'].notna() &
        df_opps['opportunity'].isna() &
        (df_opps['scheme_name'].str.strip()=='Freelance Opportunities')
    )

    df_opps.loc[mask6, 'opportunity'] = (
        'Freelance'
    )

    mask7 = (
        df_opps['placement_record_id'].notna() &
        df_opps['opportunity'].isna() &
        (df_opps['scheme_name'].str.strip()=='Art|Work: Exclusive Commissions & Opportunities') &
        (df_opps['title'].str.contains('Student Collaboration', case=False, na=False))
    )
    df_opps.loc[mask7, 'opportunity'] = (
        'Student Collaborations'    
    )
    
    mask8 = (
        df_opps['placement_record_id'].notna() &
        df_opps['opportunity'].isna() &
        (df_opps['scheme_name'].str.strip()=='Art|Work: Exclusive Commissions & Opportunities') &
        (~df_opps['title'].str.contains('Student Collaboration', case=False, na=False))
    )
    df_opps.loc[mask8, 'opportunity'] = (
        'Awards, Competitions and Projects,Freelance,Galleries, Exhibitions & "Sale or Return" displays'
    )

    mask9 = (
        df_opps['placement_record_id'].notna() &
        df_opps['opportunity'].isna() &
        (df_opps['scheme_name'].str.strip()== 'Placement and Work Experience Opportunities')
    )
    df_opps.loc[mask9, 'opportunity'] = (
        'Paid placement')
    
    mask10= (
        df_opps['placement_record_id'].isna() &
        df_opps['scheme_name'].isna()
    )

    df_opps.loc[mask10, 'scheme_name'] = ('No Placement Scheme')

    #Standardising column names.

    opp_map= {
        SID:SID,
        TC.TCID:TC.TCID,
        'job_id':TC.OID,
        'opportunity':TC.ATy,
        'state': TC.OS,
        'title': TC.ATi,
        'employer_id':TC.EmpID,
        'employer_name': TC.EmpN,
        'employer_postcode':TC.EmpPC,
        'locations':TC.EmpL,
        'employer_size':TC.EmpSiz,
        'business_areas':TC.EmpBA,
        'publish_date':TC.JPD,
        'closing_date': TC.JCD,
        'job_start_dates': TC.JSD,
        'salary': TC.Sal,
        'recruitment_agency':TC.Ag,
        'state_y':TC.EmpSta,
        'employer_tag':TC.EmpT,
        'activity_time':'activity_time',
        AY:AY,
        'scheme_name': 'scheme_name',
        'scheme_id': 'scheme_id'
    }

    df_opps = df_opps.filter(       
        opp_map.keys()
    ).rename(
        columns=opp_map
    )

    # separating out business area/ location/ opportunity type where multiple values are listed in one cell.

    business_areas={
        "bus_area_1" :'Accountancy, banking and finance',
        "bus_area_2": 'Architecture, interior and industrial design',
        "bus_area_3": 'Broadcasting, film and photography',
        "bus_area_4":'Business, consulting & management',
        "bus_area_5":'Charity and third sector',
        "bus_area_6":'Communities and Networks',
        "bus_area_7":'Creative arts and design',
        "bus_area_8":'Digital media, journalism and internet',
        "bus_area_9":'Emergency services',
        "bus_area_10": 'Energy and utilities',
        "bus_area_11": 'Engineering and manufacturing',
        "bus_area_12": 'Fashion and textiles',
        "bus_area_13": 'Fundraising and sales',
        "bus_area_14": 'Gaming and interactive entertainment',
        "bus_area_15": 'Health and social care',
        "bus_area_16": 'Hospitality, events and festivals',
        "bus_area_17": 'IT and technology',
        "bus_area_18": 'Law, law enforcement and security',
        "bus_area_19": 'Libraries, museums, galleries and heritage',
        "bus_area_20": 'Marketing, advertising and PR',
        "bus_area_21": 'Office, secretarial and administration',
        "bus_area_22": 'Professional body',
        "bus_area_23": 'Property, construction and environment',
        "bus_area_24": 'Public services, government and administration',
        "bus_area_25": 'Publishing and creative writing',
        "bus_area_26": 'Recruitment and HR',
        "bus_area_27": 'Retail, buying and merchandising',
        "bus_area_28": 'Science, research and development',
        "bus_area_29": 'Sport, leisure and tourism',
        "bus_area_30": 'Studios, workshops and co-working spaces',
        "bus_area_31": 'Teaching and education',
        "bus_area_32": 'Theatre, music and performing arts',
        "bus_area_33": 'Transport and logistics',
    }
    for k, v in business_areas.items():
        df_opps.loc[df_opps[TC.EmpBA].str.contains(v, na=False), k] = v
        

    location={

        "location_1":'East Midlands',
        "location_2":'East of England',
        "location_3":'Greater London',
        "location_4":'North East',
        "location_5":'North West',
        "location_6":'South East',
        "location_7":'South West',
        "location_8":'West Midlands',
        "location_9":'Yorkshire and the Humber',
        "location_10":'Northern Ireland',
        "location_11":'Remote',
        "location_12":'Republic of Ireland',
        "location_13":'Rest of the World',    
        "location_14":'Scotland',
        "location_15":'UK - Various',
        "location_16":'Unknown',
        "location_17":'Wales'
    }
    for k, v in location.items():
        df_opps.loc[df_opps[TC.EmpL].str.contains(v, na=False), k] = v


    opportunities={

        "opp_type_1":'Awards, Competitions and Projects',
        "opp_type_2":'Casual work',
        "opp_type_3":'Fixed term / temporary or contract',
        "opp_type_4":'Freelance',
        "opp_type_5":'Full-time',
        "opp_type_6":'Funding, Scholarships and Bursaries',
        "opp_type_7":"Galleries, Exhibitions & 'Sale or Return' displays", 
        "opp_type_8":'Graduate level jobs',
        "opp_type_9":'Graduate scheme',
        "opp_type_10":'LAU exclusive opportunities',
        "opp_type_11":'Paid placement',
        "opp_type_12":'Part-time and casual',
        "opp_type_13":'Permanent',
        "opp_type_14":'Postgraduate study',
        "opp_type_15":'Residencies and studio spaces',
        "opp_type_16":'Student Collaborations',
        "opp_type_17":'Training, short courses and mentoring', 
        "opp_type_18":'Unpaid',
        "opp_type_19":'Vacation scheme',
        "opp_type_20":'Voluntary',
        "opp_type_21":'Work shadowing and industry insights'

    }    
    for k, v in opportunities.items():
        df_opps.loc[df_opps[TC.ATy].str.contains(v, na=False), k] = v


    df_opps[TC.OT] = 'opportunity' # Hard coding object type and Service
    df_opps[TC.S]= 'Careers Service'
 
    config.debug_df(df_opps, 'tc_opportunities_TRANSFORMED')
    return dict (df_opps=df_opps)