from pmis.projects.p2507_applications.EDAReportDoc.make_eda_doc import make_doc
from pmis.projects.p2507_applications.EDAReportDoc.report_content import report_body
from pmis.projects.p2507_applications.ShapeTimeSeries.time_series_data import get_ts_data
from pmis.projects.p2507_applications.ShapeTimeSeries.data_wrangle import shape_data
from pmis.projects.p2507_applications.ShapeTimeSeries.summary_stats import plots, summary_stats_counts
import pathlib 
import matplotlib as plt


doc = make_doc()
doc.set_commentary(pathlib.Path(__file__).parent/'commentary.csv')
df= get_ts_data()
df_ts=shape_data(df)

report_body(df, df_ts, doc)

doc.save(make_pdf=True)