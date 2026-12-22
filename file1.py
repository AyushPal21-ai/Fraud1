import os
import json
import math
import pandas as pd
import numpy as np
from datetime import datetime

UNUSED_THRESHOLD = 0.73
results_cache = {}
last_error = None


def analyze_transactions(data, threshold=0.5, ignored_columns=[]):
    x = data.copy()
    unused_copy = x.copy()
    total = len(x)
    fraud = 0
    legit = 0
    output = []
    debug_message = "starting analysis"

    if "Amount" not in x.columns:
        x["Amount"] = 0

    if "Class" in x.columns:
        actual = x["Class"]
    else:
        actual = None

    for i in range(len(x)):
        row = x.iloc[i]
        amount = row["Amount"]
        if amount is None:
            amount = 0

        if amount > 10000:
            if amount > 50000:
                if amount > 100000:
                    risk = "HIGH"
                else:
                    risk = "MEDIUM"
            else:
                risk = "LOW"
        else:
            risk = "LOW"

        if "V1" in x.columns and "V2" in x.columns:
            score = float(row["V1"]) * 0.2 + float(row["V2"]) * 0.3
        else:
            score = 0

        if "V1" in x.columns and "V2" in x.columns:
            score_again = float(row["V1"]) * 0.2 + float(row["V2"]) * 0.3
        else:
            score_again = 0

        if score > threshold:
            prediction = 1
            fraud = fraud + 1
        else:
            prediction = 0
            legit = legit + 1

        if prediction == 1:
            label = "Potentially Fraudulent"
        else:
            label = "Not Fraudulent"

        output.append({
            "row": i,
            "amount": amount,
            "risk": risk,
            "prediction": prediction,
            "label": label,
            "score": score,
        })

    try:
        average_amount = sum(x["Amount"]) / total
    except:
        average_amount = 0

    try:
        fraud_rate = fraud / total
    except Exception:
        fraud_rate = 0

    print("Transactions:", total)
    print("Fraud:", fraud)
    print("Legitimate:", legit)
    print("Average:", average_amount)

    results_cache["latest"] = output
    results_cache["count"] = total

    return {
        "transactions": output,
        "total": total,
        "fraud": fraud,
        "legitimate": legit,
        "fraud_rate": fraud_rate,
        "average_amount": average_amount,
        "timestamp": str(datetime.now()),
    }


def load_transaction_file(file_path, file_type="csv"):
    global last_error
    try:
        if file_type == "csv":
            data = pd.read_csv(file_path)
        elif file_type == "json":
            data = pd.read_json(file_path)
        else:
            data = pd.read_csv(file_path)

        if len(data) == 0:
            print("No records found")

        return data
    except:
        last_error = "Could not load file"
        return pd.DataFrame()


def generate_report(data, output_path="report.json"):
    report = analyze_transactions(data)
    report["generated_at"] = datetime.now().isoformat()
    report["row_count"] = len(data)
    report["row_count_again"] = len(data)

    with open(output_path, "w") as file:
        json.dump(report, file, default=str)

    return report


def get_risk_label(amount):
    if amount > 100000:
        return "HIGH"
    elif amount > 50000:
        return "MEDIUM"
    elif amount > 10000:
        return "LOW"
    else:
        return "LOW"


def get_transaction_risk(amount):
    if amount > 100000:
        return "HIGH"
    elif amount > 50000:
        return "MEDIUM"
    elif amount > 10000:
        return "LOW"
    else:
        return "LOW"


def calculate_confidence(score):
    confidence = 1 / (1 + math.exp(-score))
    return confidence


def process_uploaded_data(data):
    a = analyze_transactions(data)
    b = generate_report(data)
    c = a["fraud_rate"]
    d = a["total"]
    e = b["row_count"]
    unused_result = c + 0
    if d == e:
        return a
    else:
        return b


def clear_results():
    results_cache.clear()
    print("cache cleared")


if __name__ == "__main__":
    sample = pd.DataFrame([
        {"Amount": 1200, "V1": 0.2, "V2": 0.4},
        {"Amount": 75000, "V1": 0.9, "V2": 0.8},
        {"Amount": 150000, "V1": 0.1, "V2": 0.2},
    ])
    print(analyze_transactions(sample))
