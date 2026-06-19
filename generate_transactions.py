import pandas as pd
from faker import Faker
import random
from datetime import datetime, timedelta
import math

fake = Faker("en_US")

merchant_data = [
    ["Walmart", "Retail", "2552 W 75th St, Naperville, IL", 41.7489, -88.2043],
    ["Target", "Retail", "1951 W Jefferson Ave, Naperville, IL", 41.7715, -88.1894],
    ["Starbucks", "Food & Beverage", "22 E Chicago Ave, Naperville, IL", 41.7729, -88.1479],
    ["McDonalds", "Food & Beverage", "1290 N Lake St, Aurora, IL", 41.7896, -88.3172],
    ["Amazon", "E-Commerce", "410 Terry Ave N, Seattle, WA", 47.6223, -122.3365],
    ["Best Buy", "Electronics", "4400 E New York St, Aurora, IL", 41.7583, -88.2098],
    ["Costco", "Retail", "1320 S Route 59, Naperville, IL", 41.7465, -88.2038],
    ["Shell", "Gas Station", "1515 Butterfield Rd, Aurora, IL", 41.7985, -88.2634],
    ["Chase ATM", "ATM", "1250 N Eola Rd, Aurora, IL", 41.7877, -88.2426],
    ["Uber", "Transportation", "1455 Market St, San Francisco, CA", 37.7752, -122.4175],
    ["Apple Store", "Electronics", "401 N Michigan Ave, Chicago, IL", 41.8896, -87.6249],
    ["Netflix", "Subscription", "100 Winchester Cir, Los Gatos, CA", 37.2595, -121.9626],
]

def random_chicago_area_home():
    return round(random.uniform(41.6000, 42.1000), 6), round(random.uniform(-88.4000, -87.5000), 6)

def calculate_distance_miles(lat1, lon1, lat2, lon2):
    r = 3958.8
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    c = 2 * math.asin(math.sqrt(a))

    return round(r * c, 2)

records = []

for i in range(10000):
    merchant = random.choice(merchant_data)

    merchant_name = merchant[0]
    merchant_category = merchant[1]
    merchant_address = merchant[2]
    merchant_lat = merchant[3]
    merchant_lon = merchant[4]

    home_lat, home_lon = random_chicago_area_home()

    transaction_type = random.choice(["POS", "ATM", "E-Commerce", "Mobile Transfer"])
    amount = round(random.uniform(2.50, 1500.00), 2)

    distance = calculate_distance_miles(home_lat, home_lon, merchant_lat, merchant_lon)

    fraud_label = "No"
    if distance > 500 and amount > 300:
        fraud_label = random.choice(["Yes", "No", "No"])
    elif amount > 1200:
        fraud_label = random.choice(["Yes", "No", "No", "No"])

    records.append({
        "Transaction_ID": f"TXN{i+1:06}",
        "Customer_ID": f"CUST{random.randint(10000, 99999)}",
        "Customer_Name": fake.name(),
        "Masked_Account_Number": f"XXXX-XXXX-XXXX-{random.randint(1000, 9999)}",
        "Home_Address": fake.address().replace("\n", ", "),
        "Home_Latitude": home_lat,
        "Home_Longitude": home_lon,
        "Transaction_Timestamp": fake.date_time_between(start_date="-1y", end_date="now"),
        "Transaction_Type": transaction_type,
        "Payment_Method": random.choice(["Debit Card", "Credit Card", "ACH", "Mobile Wallet"]),
        "Card_Type": random.choice(["Visa", "Mastercard", "American Express", "Discover"]),
        "Device_Type": random.choice(["Mobile App", "Web Browser", "Physical Card", "ATM Terminal"]),
        "Merchant_Name": merchant_name,
        "Merchant_Category": merchant_category,
        "Transaction_Location_Address": merchant_address,
        "Transaction_Latitude": merchant_lat,
        "Transaction_Longitude": merchant_lon,
        "Distance_From_Home_Miles": distance,
        "Amount": amount,
        "Transaction_Status": random.choice(["Approved", "Approved", "Approved", "Declined", "Pending"]),
        "Fraud_Label": fraud_label
    })

df = pd.DataFrame(records)

df.to_excel("enhanced_banking_transactions.xlsx", index=False)
df.to_csv("enhanced_banking_transactions.csv", index=False)

print("Done! Created enhanced_banking_transactions.xlsx and enhanced_banking_transactions.csv with 10,000 rows.")