import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from pathlib import Path

df = pd.read_csv("transactions_with_home_work_destination.csv")

def get_shp(folder):
    files = list(Path(folder).glob("*.shp"))
    if not files:
        raise FileNotFoundError(f"No .shp file found in {folder}")
    return str(files[0])

zips = gpd.read_file(get_shp("Shapefiles/ZIPs")).to_crs("EPSG:4326")
counties = gpd.read_file(get_shp("Shapefiles/Counties")).to_crs("EPSG:4326")
states = gpd.read_file(get_shp("Shapefiles/States")).to_crs("EPSG:4326")

def enrich_location(data, lat_col, lon_col, prefix):
    points = gpd.GeoDataFrame(
        data.copy(),
        geometry=[Point(xy) for xy in zip(data[lon_col], data[lat_col])],
        crs="EPSG:4326"
    )

    points = gpd.sjoin(
        points,
        zips[["ZCTA5CE20", "geometry"]],
        how="left",
        predicate="within"
    ).rename(columns={"ZCTA5CE20": f"{prefix}_ZIP"})
    points = points.drop(columns=["index_right"], errors="ignore")

    points = gpd.sjoin(
        points,
        counties[["NAME", "geometry"]],
        how="left",
        predicate="within"
    ).rename(columns={"NAME": f"{prefix}_County"})
    points = points.drop(columns=["index_right"], errors="ignore")

    points = gpd.sjoin(
        points,
        states[["NAME", "STUSPS", "geometry"]],
        how="left",
        predicate="within"
    ).rename(columns={
        "NAME": f"{prefix}_State",
        "STUSPS": f"{prefix}_State_Code"
    })
    points = points.drop(columns=["index_right", "geometry"], errors="ignore")

    return pd.DataFrame(points)

print("Enriching home locations...")
df = enrich_location(df, "Home_Latitude", "Home_Longitude", "Home")

print("Enriching work locations...")
df = enrich_location(df, "Work_Latitude", "Work_Longitude", "Work")

print("Enriching destination locations...")
df = enrich_location(df, "Destination_Latitude", "Destination_Longitude", "Destination")

df["Theft_Case"] = df["Fraud_Label"].apply(lambda x: 1 if str(x).lower() == "yes" else 0)

leaderboard = (
    df[df["Theft_Case"] == 1]
    .groupby([
        "Home_County",
        "Home_State_Code",
        "Destination_County",
        "Destination_State_Code",
        "Destination_City_State"
    ])
    .agg(
        Theft_Cases=("Theft_Case", "sum"),
        Total_Stolen_Amount=("Transaction_Amount", "sum"),
        Average_Stolen_Amount=("Transaction_Amount", "mean")
    )
    .reset_index()
    .sort_values("Theft_Cases", ascending=False)
)

leaderboard["Total_Stolen_Amount"] = leaderboard["Total_Stolen_Amount"].round(2)
leaderboard["Average_Stolen_Amount"] = leaderboard["Average_Stolen_Amount"].round(2)

df.to_csv("transactions_geo_enriched.csv", index=False)
leaderboard.to_csv("theft_destination_leaderboard.csv", index=False)

print("DONE.")
print("Created transactions_geo_enriched.csv")
print("Created theft_destination_leaderboard.csv")
print(leaderboard.head(10))