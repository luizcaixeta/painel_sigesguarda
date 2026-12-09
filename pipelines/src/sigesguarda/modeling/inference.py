# %%
import mlflow.pyfunc

from sigesguarda.modeling.config import FEATURES
from sigesguarda.modeling.data import (
    SQL_DIR,
    load_sql_into_dataframe,
    read_sql,
)

GOLD_QUERY = read_sql(SQL_DIR, 'load_gold_data', 'gold_query.sql')

model = mlflow.pyfunc.load_model('models:/m-8a52ff93a1144b738a3df621d861947a')

df = load_sql_into_dataframe(GOLD_QUERY)

X = df.loc[:, FEATURES].head(250)

predicts = model.predict(X)

print(predicts)
# %%
