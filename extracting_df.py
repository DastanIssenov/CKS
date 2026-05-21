
from config import DB_PARAMS
import pandas as pd
from sqlalchemy import create_engine

def extract(conn_params: dict) -> pd.DataFrame:
    engine = create_engine(f"postgresql://{conn_params['user']}:{conn_params['password']}@{conn_params['host']}:{conn_params['port']}/{conn_params['dbname']}")
    df = pd.read_sql("SELECT * FROM sdu_cks.segmentation_group", engine)
    return df, engine
