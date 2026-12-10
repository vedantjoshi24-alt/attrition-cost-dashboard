"""Attrition-risk models on IBM's FICTIONAL dataset. Run: python ml.py"""
import json, pathlib
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score, recall_score, precision_score, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

HERE = pathlib.Path(__file__).parent
DROP = ["EmployeeCount", "Over18", "StandardHours", "EmployeeNumber", "DailyRate", "HourlyRate", "MonthlyRate"]
SENSITIVE = ["Gender", "Age", "MaritalStatus"]   # kept out of the model, used only to check fairness
CV = StratifiedKFold(5, shuffle=True, random_state=42)


def load():
    return pd.read_csv(HERE / "data" / "ibm_attrition.csv", encoding="utf-8-sig")


def pipeline(X, model):
    cat = [c for c in X.columns if not pd.api.types.is_numeric_dtype(X[c])]
    num = [c for c in X.columns if c not in cat]
    return make_pipeline(ColumnTransformer([("c", OneHotEncoder(handle_unknown="ignore"), cat),
                                            ("n", StandardScaler(), num)]), model)


def oof(X, y, model):
    return cross_val_predict(pipeline(X, model), X, y, cv=CV, method="predict_proba")[:, 1]


def main():
    df = load()
    y = (df["Attrition"] == "Yes").astype(int)
    X = df.drop(columns=["Attrition"] + DROP + SENSITIVE)
    ratio = (y == 0).sum() / y.sum()
    models = {
        "Logistic regression": LogisticRegression(max_iter=5000, class_weight="balanced"),
        "Random forest": RandomForestClassifier(500, min_samples_leaf=5, class_weight="balanced", random_state=42),
        "Gradient boosting (XGBoost)": XGBClassifier(n_estimators=200, max_depth=3, learning_rate=0.05,
                                                     scale_pos_weight=ratio, random_state=42),
    }
    out = {"rows": len(df), "leavers": int(y.sum()), "baseline_accuracy": float(1 - y.mean()), "models": {}}
    for name, m in models.items():
        p = oof(X, y, m)
        pred = (p >= .5).astype(int)
        out["models"][name] = dict(roc_auc=roc_auc_score(y, p), pr_auc=average_precision_score(y, p),
                                   recall=recall_score(y, pred), precision=precision_score(y, pred),
                                   accuracy=float((pred == y).mean()),
                                   confusion=confusion_matrix(y, pred).tolist())
        if name == "Logistic regression":
            fair = {}
            groups = {"Gender": df["Gender"], "Age": pd.cut(df["Age"], [0, 29, 39, 49, 99],
                                                           labels=["18-29", "30-39", "40-49", "50+"])}
            for g, s in groups.items():
                for v in s.unique():
                    mask = (s == v).to_numpy()
                    fair[f"{g}: {v}"] = dict(n=int(mask.sum()), recall=recall_score(y[mask], pred[mask]),
                                             false_alarm=float(pred[mask & (y == 0).to_numpy()].mean()))
            out["fairness"] = fair

    # Unweighted model gives usable probabilities for money calculations.
    p = oof(X, y, LogisticRegression(max_iter=5000))
    out["calibration"] = dict(mean_predicted=float(p.mean()), actual=float(y.mean()))
    cost = df["JobLevel"].map({1: 9965, 2: 27609, 3: 27609, 4: 52989, 5: 52989}).to_numpy()
    action, effect = 1000, 0.30   # assumptions
    value = lambda flag: float((flag * (effect * cost * y.to_numpy() - action)).sum())
    out["threshold"] = dict(action_cost=action, effectiveness=effect,
                            cost_based=dict(flagged=int((p > action / (effect * cost)).sum()),
                                            net=value(p > action / (effect * cost))),
                            half=dict(flagged=int((p > .5).sum()), net=value(p > .5)),
                            everyone=dict(flagged=len(y), net=value(np.ones(len(y)))))

    full = pipeline(X, LogisticRegression(max_iter=5000)).fit(X, y)
    names = full[0].get_feature_names_out()
    coef = pd.Series(full[-1].coef_[0], index=[n.split("__", 1)[1] for n in names])
    out["drivers"] = coef.reindex(coef.abs().sort_values(ascending=False).index).head(10).to_dict()
    out["predicted_by_department"] = (pd.DataFrame({"d": df["Department"], "p": p, "cost": cost, "loss": p * cost})
                                      .groupby("d").agg(headcount=("p", "size"), risk=("p", "mean"),
                                                        cost_per_leaver=("cost", "mean"), expected_loss=("loss", "sum"))
                                      .reset_index().to_dict("records"))
    (HERE / "data" / "metrics.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
