import pandas as pd
from faker import Faker
import random
import math

fake = Faker("en_US")

destination_locations = [
    ["Austin, TX", "100 Congress Ave, Austin, TX", 30.2672, -97.7431],
    ["Dallas, TX", "901 Main St, Dallas, TX", 32.7767, -96.7970],
    ["Chicago, IL", "233 S Wacker Dr, Chicago, IL", 41.8789, -87.6359],
    ["Aurora, IL", "44 E Downer Pl, Aurora, IL", 41.7606, -88.3201],
    ["Naperville, IL", "400 S Eagle St, Naperville, IL", 41.7508, -88.1535],
    ["Seattle, WA", "410 Terry Ave N, Seattle, WA", 47.6223, -122.3365],
    ["San Francisco, CA", "1455 Market St, San Francisco, CA", 37.7752, -122.4175],
    ["New York, NY", "11 Wall St, New York, NY", 40.7074, -74.0113],
]

transaction_types = [
    "ATM Withdrawal",
    "E-Commerce",
    "Venmo Peer-to-Peer",
    "Zelle Transfer",
    "Credit Card Purchase",
    "Utility Payment"
]

def random_chicago_area_location():
    return round(random.uniform(41.6000, 42.1000), 6), round(random.uniform(-88.4000, -87.5000), 6)

def distance_miles(lat1, lon1, lat2, lon2):
    r = 3958.8
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    c = 2 * math.asin(math.sqrt(a))
    return round(r * c, 2)

records = []

for i in range(10000):
    home_lat, home_lon = random_chicago_area_location()
    work_lat, work_lon = random_chicago_area_location()

    destination = random.choice(destination_locations)
    destination_city_state, destination_address, dest_lat, dest_lon = destination

    transaction_type = random.choice(transaction_types)
    amount = round(random.uniform(5, 2500), 2)

    dist_home_to_dest = distance_miles(home_lat, home_lon, dest_lat, dest_lon)

    recipient_added = random.choice(["Yes", "No"]) if transaction_type in ["Venmo Peer-to-Peer", "Zelle Transfer"] else "N/A"

    fraud_label = "No"
    if dist_home_to_dest > 500 and amount > 500:
        fraud_label = random.choice(["Yes", "Yes", "No"])
    elif transaction_type in ["Zelle Transfer", "Venmo Peer-to-Peer"] and recipient_added == "No" and amount > 750:
        fraud_label = random.choice(["Yes", "Yes", "No"])
    elif amount > 1800:
        fraud_label = random.choice(["Yes", "No", "No"])

    records.append({
        "Transaction_ID": f"TXN{i+1:06}",
        "Customer_ID": f"CUST{random.randint(10000, 99999)}",
        "Customer_Name": fake.name(),
        "Masked_Account_Number": f"XXXX-XXXX-XXXX-{random.randint(1000, 9999)}",

        "Transaction_Type": transaction_type,
        "Transaction_Amount": amount,
        "Payment_Rail": random.choice(["Card Network", "ACH", "Zelle", "Venmo", "ATM Network"]),
        "Recipient_Account_Previously_Added": recipient_added,

        "Home_Address": fake.address().replace("\n", ", "),
        "Home_Latitude": home_lat,
        "Home_Longitude": home_lon,

        "Work_Address": fake.address().replace("\n", ", "),
        "Work_Latitude": work_lat,
        "Work_Longitude": work_lon,

        "Destination_Address": destination_address,
        "Destination_City_State": destination_city_state,
        "Destination_Latitude": dest_lat,
        "Destination_Longitude": dest_lon,

        "Distance_Home_To_Destination_Miles": dist_home_to_dest,
        "Fraud_Label": fraud_label
    })

df = pd.DataFrame(records)

df.to_csv("transactions_with_home_work_destination.csv", index=False)
df.to_excel("transactions_with_home_work_destination.xlsx", index=False)

print("Done.")
print("Created transactions_with_home_work_destination.csv")
print("Created transactions_with_home_work_destination.xlsx")