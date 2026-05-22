from pmis import Config
from pmis.helpers import CoverDoc, BrandColours
from pathlib import Path 
import numpy as np
from matplotlib import pyplot as plt
bc= BrandColours (plt)

def make_doc():
    return CoverDoc(
        Path(__file__).parent,
        Config(),
        'Exploratory Data Analysis (Student Number Prediction). DRAFT REPORT',
        'Autumn 2025',
        'DRAFT - JB',
        'Draft document to present preliminary analysis to Admissions team for discussion (in advance of SNP model).'
    )