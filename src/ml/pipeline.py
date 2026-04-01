"""scikit-learn pipeline definition for attrition prediction."""

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# Features used by the model
NUMERIC_FEATURES = [
    "age",
    "tenure_years",
    "salary",
    "satisfaction_score",
    "avg_hours_weekly",
    "promotions",
    "remote_ratio",
    "last_evaluation",
]

CATEGORICAL_FEATURES = ["department"]

ALL_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def build_pipeline(n_estimators: int = 100, random_state: int = 42) -> Pipeline:
    """Build and return an untrained sklearn Pipeline.

    The pipeline includes:
    1. A ColumnTransformer that scales numeric features and one-hot encodes
       the department column.
    2. A RandomForestClassifier.
    """
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                CATEGORICAL_FEATURES,
            ),
        ]
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=n_estimators,
                    random_state=random_state,
                    class_weight="balanced",
                ),
            ),
        ]
    )
    return pipeline
