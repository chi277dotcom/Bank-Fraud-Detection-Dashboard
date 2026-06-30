import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from pathlib import Path

df = pd.read_csv("enhanced_banking_transactions.csv")

def get_shp(folder):
    shp_files = list(Path(folder).glob("*.shp"))
    if not shp_files:
        raise FileNotFoundError(f"No .shp file found in {folder}")
    return str(shp_files[0])

zip_file = get_shp("Shapefiles/ZIPs")
county_file = get_shp("Shapefiles/Counties")
state_file = get_shp("Shapefiles/States")

zips = gpd.read_file(zip_file).to_crs("EPSG:4326")
counties = gpd.read_file(county_file).to_crs("EPSG:4326")
states = gpd.read_file(state_file).to_crs("EPSG:4326")

def add_geo_fields(data, lat_col, lon_col, prefix):
    points = gpd.GeoDataFrame(
        data.copy(),
        geometry=[Point(xy) for xy in zip(data[lon_col], data[lat_col])],
        crs="EPSG:4326"
    )

    points = gpd.sjoin(points, zips[["ZCTA5CE20", "geometry"]], how="left", predicate="within")
    points = points.rename(columns={"ZCTA5CE20": f"{prefix}_ZIP"})
    points = points.drop(columns=["index_right"], errors="ignore")

    points = gpd.sjoin(points, counties[["NAME", "geometry"]], how="left", predicate="within")
    points = points.rename(columns={"NAME": f"{prefix}_County"})
    points = points.drop(columns=["index_right"], errors="ignore")

    points = gpd.sjoin(points, states[["NAME", "STUSPS", "geometry"]], how="left", predicate="within")
    points = points.rename(columns={"NAME": f"{prefix}_State", "STUSPS": f"{prefix}_State_Code"})
    points = points.drop(columns=["index_right", "geometry"], errors="ignore")

    return pd.DataFrame(points)

print("Adding home ZIP/county/state...")
df = add_geo_fields(df, "Home_Latitude", "Home_Longitude", "Home")

print("Adding transaction ZIP/county/state...")
df = add_geo_fields(df, "Transaction_Latitude", "Transaction_Longitude", "Transaction")

df["Theft_Case"] = df["Fraud_Label"].apply(lambda x: 1 if str(x).lower() == "yes" else 0)

leaderboard_zip = (
    df[df["Theft_Case"] == 1]
    .groupby(["Home_ZIP", "Transaction_ZIP"])
    .size()
    .reset_index(name="Theft_Cases")
    .sort_values("Theft_Cases", ascending=False)
)

leaderboard_county = (
    df[df["Theft_Case"] == 1]
    .groupby(["Home_County", "Home_State_Code", "Transaction_County", "Transaction_State_Code"])
    .size()
    .reset_index(name="Theft_Cases")
    .sort_values("Theft_Cases", ascending=False)
)

df.to_csv("banking_transactions_geo_enriched.csv", index=False)
leaderboard_zip.to_csv("theft_zip_route_leaderboard.csv", index=False)
leaderboard_county.to_csv("theft_county_route_leaderboard.csv", index=False)

print("DONE.")
print("Created banking_transactions_geo_enriched.csv")
print("Created theft_zip_route_leaderboard.csv")
print("Created theft_county_route_leaderboard.csv")
print("\nTop ZIP routes:")
print(leaderboard_zip.head(10))
print("\nTop county routes:")
print(leaderboard_county.head(10))