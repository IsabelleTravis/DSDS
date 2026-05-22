from pmis.tables import Base, mapped_fk
from pmis.tables._mixins import StateMixin
from . import AnalysisTable
from datetime import datetime 
from sqlalchemy.orm import Mapped, mapped_column
from pmis.metrics.probabilities import SNPredictions

class PredictionInstance(Base):
    """Index for predictions."""
    __tablename__ = 'analysis_prediction_instance'

    instance_id: Mapped[int] = mapped_column(primary_key=True)
    date_created: Mapped[datetime]
    label: Mapped[str]

class StudentNumberPrediction(Base, AnalysisTable, StateMixin, SNPredictions.mixin):
    """Table containing student number predictions."""
    __tablename__ = 'analysis_student_number_prediction'

    instance_id = mapped_fk(PredictionInstance)
    
    