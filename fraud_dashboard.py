import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Bank Fraud Monitoring System",
    page_icon="🏦",
    layout="wide"
)

df = pd.read_csv("transactions_geo_enriched.csv")
leaderboard = pd.read_csv("theft_destination_leaderboard.csv")

df["Risk_Score"] = 0

df.loc[df["Transaction_Amount"] > 1000, "Risk_Score"] += 30
df.loc[df["Distance_Home_To_Destination_Miles"] > 500, "Risk_Score"] += 40
df.loc[df["Transaction_Type"] == "ATM Withdrawal", "Risk_Score"] += 10
df.loc[df["Transaction_Type"] == "E-Commerce", "Risk_Score"] += 10
df.loc[df["Recipient_Account_Previously_Added"] == "No", "Risk_Score"] += 15

df["Risk_Level"] = pd.cut(
    df["Risk_Score"],
    bins=[-1, 30, 60, 100],
    labels=["Low", "Medium", "High"]
)

st.title("🏦 Bank Fraud Monitoring System")
st.caption("Synthetic banking fraud detection dashboard using Python, Pandas, Streamlit, and U.S. Census polygon shapefiles.")

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Choose a page",
    [
        "Executive Overview",
        "Live Fraud Alerts",
        "Transaction Explorer",
        "Destination Risk",
        "Customer Lookup",
        "Theft Destination Leaderboard"
    ]
)

st.sidebar.divider()

risk_filter = st.sidebar.multiselect(
    "Risk Level",
    options=["Low", "Medium", "High"],
    default=["Low", "Medium", "High"]
)

filtered_df = df[df["Risk_Level"].astype(str).isin(risk_filter)]

if page == "Executive Overview":
    total = len(filtered_df)
    high_risk = len(filtered_df[filtered_df["Risk_Level"] == "High"])
    medium_risk = len(filtered_df[filtered_df["Risk_Level"] == "Medium"])
    low_risk = len(filtered_df[filtered_df["Risk_Level"] == "Low"])
    fraud_rate = round((high_risk / total) * 100, 2) if total > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Transactions", f"{total:,}")
    col2.metric("High Risk Alerts", f"{high_risk:,}")
    col3.metric("Medium Risk", f"{medium_risk:,}")
    col4.metric("High Risk Rate", f"{fraud_rate}%")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Risk Level Breakdown")
        fig = px.pie(filtered_df, names="Risk_Level", hole=0.45)
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Transactions by Type")
        fig = px.histogram(filtered_df, x="Transaction_Type", color="Risk_Level")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Destination Map")
    map_df = filtered_df.rename(columns={
        "Destination_Latitude": "lat",
        "Destination_Longitude": "lon"
    })
    st.map(map_df[["lat", "lon"]])

elif page == "Live Fraud Alerts":
    st.header("🚨 Live Fraud Alerts")

    alerts = filtered_df.sort_values("Risk_Score", ascending=False).head(25)

    for _, row in alerts.iterrows():
        with st.expander(
            f"{row['Risk_Level']} Risk | {row['Transaction_ID']} | "
            f"${row['Transaction_Amount']} to {row['Destination_City_State']}"
        ):
            st.write(f"**Customer:** {row['Customer_Name']} ({row['Customer_ID']})")
            st.write(f"**Transaction Type:** {row['Transaction_Type']}")
            st.write(f"**Payment Rail:** {row['Payment_Rail']}")
            st.write(f"**Destination:** {row['Destination_Address']}")
            st.write(f"**Distance Home to Destination:** {row['Distance_Home_To_Destination_Miles']} miles")
            st.write(f"**Recipient Previously Added:** {row['Recipient_Account_Previously_Added']}")
            st.write(f"**Risk Score:** {row['Risk_Score']}/100")
            st.write(f"**Fraud Label:** {row['Fraud_Label']}")

elif page == "Transaction Explorer":
    st.header("🔎 Transaction Explorer")
    st.dataframe(filtered_df, use_container_width=True)

    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download Filtered Transactions",
        csv,
        "filtered_transactions.csv",
        "text/csv"
    )

elif page == "Destination Risk":
    st.header("📍 Destination Risk Analysis")

    destination_summary = filtered_df.groupby("Destination_City_State").agg(
        Total_Transactions=("Transaction_ID", "count"),
        Average_Amount=("Transaction_Amount", "mean"),
        Average_Risk_Score=("Risk_Score", "mean"),
        High_Risk_Count=("Risk_Level", lambda x: (x == "High").sum()),
        Fraud_Cases=("Fraud_Label", lambda x: (x == "Yes").sum())
    ).reset_index()

    destination_summary["Average_Amount"] = destination_summary["Average_Amount"].round(2)
    destination_summary["Average_Risk_Score"] = destination_summary["Average_Risk_Score"].round(2)

    st.dataframe(
        destination_summary.sort_values("Fraud_Cases", ascending=False),
        use_container_width=True
    )

    fig = px.bar(
        destination_summary.sort_values("Fraud_Cases", ascending=False).head(15),
        x="Fraud_Cases",
        y="Destination_City_State",
        orientation="h",
        title="Top Destinations by Fraud Cases"
    )
    st.plotly_chart(fig, use_container_width=True)

elif page == "Customer Lookup":
    st.header("👤 Customer Lookup")

    search = st.text_input("Search by Customer ID, Customer Name, or Transaction ID")

    if search:
        results = df[
            df["Customer_ID"].astype(str).str.contains(search, case=False, na=False) |
            df["Customer_Name"].astype(str).str.contains(search, case=False, na=False) |
            df["Transaction_ID"].astype(str).str.contains(search, case=False, na=False)
        ]

        st.write(f"Found {len(results)} matching records.")
        st.dataframe(results, use_container_width=True)

elif page == "Theft Destination Leaderboard":
    st.header("🏆 Theft Destination Leaderboard")
    st.write("Ranks where suspicious or stolen funds appear to be ending up based on home-to-destination geography.")

    st.dataframe(leaderboard, use_container_width=True)

    leaderboard["Route"] = (
        leaderboard["Home_County"].astype(str)
        + ", "
        + leaderboard["Home_State_Code"].astype(str)
        + " → "
        + leaderboard["Destination_City_State"].astype(str)
    )

    fig = px.bar(
        leaderboard.head(15),
        x="Theft_Cases",
        y="Route",
        orientation="h",
        title="Top Home-to-Destination Theft Routes"
    )

    st.plotly_chart(fig, use_container_width=True)