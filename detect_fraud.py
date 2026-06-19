import pandas as pd

df = pd.read_csv("enhanced_banking_transactions.csv")

def fraud_reason(row):
    reasons = []

    if row["Amount"] > 1000:
        reasons.append("High transaction amount")

    if row["Distance_From_Home_Miles"] > 500:
        reasons.append("Transaction far from home")

    if row["Transaction_Status"] == "Declined":
        reasons.append("Declined transaction")

    if row["Transaction_Type"] == "ATM" and row["Amount"] > 500:
        reasons.append("Large ATM withdrawal")

    if row["Merchant_Category"] == "E-Commerce" and row["Amount"] > 750:
        reasons.append("Large e-commerce purchase")

    if len(reasons) == 0:
        return "Normal"

    return "; ".join(reasons)

df["Fraud_Risk_Reason"] = df.apply(fraud_reason, axis=1)

df["Fraud_Risk_Level"] = df["Fraud_Risk_Reason"].apply(
    lambda x: "Low" if x == "Normal"
    else "High" if ";" in x
    else "Medium"
)

suspicious = df[df["Fraud_Risk_Level"] != "Low"]

suspicious.to_excel("suspicious_transactions_report.xlsx", index=False)

print("Fraud detection complete.")
print(f"Total transactions analyzed: {len(df)}")
print(f"Suspicious transactions found: {len(suspicious)}")
print("Created suspicious_transactions_report.xlsx")