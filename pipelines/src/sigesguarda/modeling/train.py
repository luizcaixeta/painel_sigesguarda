import os

import mlflow
import numpy as np
from dotenv import load_dotenv
from mlflow.models import infer_signature
from mlflow.sklearn import log_model as log_sklearn_model
from sklearn.compose import ColumnTransformer
from sklearn.metrics import make_scorer
from sklearn.model_selection import cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBRegressor

from sigesguarda.modeling.config import (
    ALIAS_NAME,
    FEATURES,
    FEATURES_CATEGORICAS,
    FEATURES_NUMERICAS,
    MLFLOW_MODEL_NAME,
    TARGET,
    params,
)
from sigesguarda.modeling.data import (
    SQL_DIR,
    load_sql_into_dataframe,
    read_sql,
)
from sigesguarda.modeling.registry import promote_version
from sigesguarda.modeling.split import make_time_series_split

load_dotenv()

MLFLOW_TRACKING_URI = str(os.getenv('MLFLOW_TRACKING_URI'))

GOLD_QUERY = read_sql(SQL_DIR, 'load_gold_data', 'gold_query.sql')


def total_error(y_true, y_pred) -> float:
    return float(np.sum(y_pred) - np.sum(y_true))


def relative_bias(y_true, y_pred) -> float:
    actual_total = float(np.sum(y_true))

    if actual_total == 0:
        return 0.0

    return total_error(y_true, y_pred) / actual_total


def build_pipeline() -> Pipeline:
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), FEATURES_NUMERICAS),
            (
                'cat',
                OneHotEncoder(handle_unknown='ignore', sparse_output=False),
                FEATURES_CATEGORICAS,
            ),
        ]
    )

    model = XGBRegressor(**params)

    return Pipeline(
        steps=[
            ('preprocessor', preprocessor),
            ('model', model),
        ]
    )


def log_cv_metrics(cv_results: dict) -> None:
    error_folds = cv_results['test_error']
    mae_folds = -cv_results['test_mae']
    bias_folds = cv_results['test_bias']
    poisson_folds = -cv_results['test_poisson_deviance']

    # Step 1 = 2017-01, step 2 = 2017-02, etc.
    for step, (error, mae, bias, poisson) in enumerate(
        zip(error_folds, mae_folds, bias_folds, poisson_folds),
        start=1,
    ):
        mlflow.log_metrics(
            {
                'validation_error': float(error),
                'validation_MAE': float(mae),
                'validation_bias': float(bias),
                'validation_PoissonDeviance': float(poisson),
            },
            step=step,
        )

    mlflow.log_metrics({
        'CV_error_mean': float(np.mean(error_folds)),
        'CV_MAE_mean': float(np.mean(mae_folds)),
        'CV_bias_mean': float(np.mean(bias_folds)),
        'CV_PoissonDeviance_mean': float(np.mean(poisson_folds)),
    })


def main() -> Pipeline:

    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    mlflow.set_experiment('SIGESGUARDA training')

    # 1. Dados
    df_ml = load_sql_into_dataframe(GOLD_QUERY)

    X = df_ml[FEATURES]
    y = df_ml[TARGET]

    # 2. Pre-processamento + 3. Modelo
    pipeline = build_pipeline()

    # 4. Validacao temporal: primeiro fold em 2017-01, depois mes a mes
    splitter = make_time_series_split(df_ml)

    scoring = {
        'error': make_scorer(total_error),
        'mae': 'neg_mean_absolute_error',
        'bias': make_scorer(relative_bias),
        'poisson_deviance': 'neg_mean_poisson_deviance',
    }

    mlflow.set_experiment('SIGESGUARDA training')

    with mlflow.start_run():
        mlflow.log_params(params)

        cv_results = cross_validate(
            estimator=pipeline,
            X=X,
            y=y,
            cv=splitter,
            scoring=scoring,
            return_train_score=False,
            n_jobs=1,
        )

        log_cv_metrics(cv_results)

        pipeline.fit(X, y)

        input_example = X.head(5).copy()
        example_predictions = pipeline.predict(input_example)

        signature = infer_signature(
            model_input=input_example,
            model_output=example_predictions,
        )

        model_info = log_sklearn_model(
            sk_model=pipeline,
            name='model',
            registered_model_name=MLFLOW_MODEL_NAME,
            signature=signature,
            input_example=input_example,
        )

        registered_version = str(model_info.registered_model_version)

        promote_version(
            model_name=MLFLOW_MODEL_NAME,
            alias_name=ALIAS_NAME,
            version=registered_version,
        )

        mlflow.set_tags({
            'registered_model_name': (MLFLOW_MODEL_NAME),
            'registered_model_version': str(registered_version),
            'promoted_alias': (ALIAS_NAME),
            'promotion_status': 'promoted',
        })

    return pipeline


if __name__ == '__main__':
    main()
