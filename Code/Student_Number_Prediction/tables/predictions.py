from pmis.tables import Base, mapped_fk, auto_def
from . import FactTable
from pmis.tables._mixins import StateMixin, CharacteristicMixin
from datetime import datetime 
from sqlalchemy.orm import Mapped, mapped_column
from pmis.metrics.predictions import Predictions
from pmis.metrics.probabilities import SNProbabilities
from pmis.metrics import cumulative
from pmis.metrics.time_series import TimeSeriesCurrency
from pmis.metrics.recruitment import recruitment_factory
from pmis.tables.fact.student_history import HistoryMixin
from pmis.abbr import *


class PredictedNumbers(Base, FactTable, StateMixin, Predictions.mixin):
    """Averaged student number predictions.
    
    Table designed to be populated after a new instance of prediction is
    added to the relevant analysis table, average the last instances. 
    """
    __tablename__ = 'fact_predicted_numbers'
    always_group = ['acad_year', 'last_instance_id']

    last_instance_id:Mapped['str'] =mapped_column(nullable=False, **auto_def('Unknown'))





class ProbabilityEnrolment (
    Base, 
    FactTable, 
    HistoryMixin,
    TimeSeriesCurrency.mixin,
    SNProbabilities.mixin,
    ):
    """Counts and probabilities of enrolment per application stage."""
    __tablename__ = "fact_probabilities"

    @classmethod
    def get_groups(self):
        """Overwriting parent method"""
        return [
            (AY, Dt.A, Dt.N, L, ),
            (AY, Dt.A, Dt.N, L, CSC, ),
            (AY, Dt.A, Dt.N, L, CSC, SUBJ, ),
            (AY, Dt.A, Dt.N, L, CSC, SNP.M, ),
            (AY, Dt.A, Dt.N, L, CSC, SNP.M, SUBJ, ),
        ]
    current_state_code:Mapped[str]=mapped_column(nullable=True, **auto_def('Unknown'))
    month_application:Mapped[str]=mapped_column(nullable=True, **auto_def('Unknown'))
    month_state:Mapped[str]=mapped_column(nullable=False, **auto_def('Unknown'))