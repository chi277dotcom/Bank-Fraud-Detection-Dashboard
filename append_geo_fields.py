import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from pathlib import Path

# --------------------------------------------------
# 1. Load the synthetic banking transaction dataset
# --------------------------------------------------

df = pd.read_csv("transactions_with_home_work_destination.csv")

print(f"Loaded {len(df):,} transactions.")


# --------------------------------------------------
# 2. Find the Census shapefiles
# --------------------------------------------------

def get_shp(folder):
    files = list(Path(folder).glob("*.shp"))

    if not files:
        raise FileNotFoundError(
            f"No .shp file was found inside: {folder}"
        )

    return str(files[0])


zip_file = get_shp("Shapefiles/ZIPs")
county_file = get_shp("Shapefiles/Counties")
state_file = get_shp("Shapefiles/States")

dma_file = "Shapefiles/DMA/nielsen-dma-markets.geo.json"


# --------------------------------------------------
# 3. Load all polygon boundary files
# --------------------------------------------------

print("Loading ZIP polygons...")
zips = gpd.read_file(zip_file).to_crs("EPSG:4326")

print("Loading county polygons...")
counties = gpd.read_file(county_file).to_crs("EPSG:4326")

print("Loading state polygons...")
states = gpd.read_file(state_file).to_crs("EPSG:4326")

print("Loading DMA polygons...")
dma = gpd.read_file(dma_file).to_crs("EPSG:4326")

# Remove empty geographic shapes
dma = dma[dma.geometry.notna()].copy()

print("DMA file columns:")
print(list(dma.columns))


# --------------------------------------------------
# 4. Detect the DMA-name column
# --------------------------------------------------

possible_dma_columns = [
    "DMA",
    "dma",
    "DMA_NAME",
    "dma_name",
    "NAME",
    "name",
    "MARKET",
    "market",
    "DMA1",
    "dma1"
]

dma_name_column = None

for column in possible_dma_columns:
    if column in dma.columns:
        dma_name_column = column
        break

if dma_name_column is None:
    raise ValueError(
        "Could not automatically identify the DMA-name column. "
        f"Available DMA columns are: {list(dma.columns)}"
    )

print(f"Using '{dma_name_column}' as the DMA-name field.")


# --------------------------------------------------
# 5. Add ZIP, county, state and DMA to one location
# --------------------------------------------------

def enrich_location(data, lat_col, lon_col, prefix):
    print(f"Enriching {prefix.lower()} location...")

    points = gpd.GeoDataFrame(
        data.copy(),
        geometry=[
            Point(longitude, latitude)
            for longitude, latitude in zip(
                data[lon_col],
                data[lat_col]
            )
        ],
        crs="EPSG:4326"
    )

    # ZIP spatial join
    points = gpd.sjoin(
        points,
        zips[["ZCTA5CE20", "geometry"]],
        how="left",
        predicate="within"
    )

    points = points.rename(
        columns={"ZCTA5CE20": f"{prefix}_ZIP"}
    )

    points = points.drop(
        columns=["index_right"],
        errors="ignore"
    )

    # County spatial join
    points = gpd.sjoin(
        points,
        counties[["NAME", "geometry"]],
        how="left",
        predicate="within"
    )

    points = points.rename(
        columns={"NAME": f"{prefix}_County"}
    )

    points = points.drop(
        columns=["index_right"],
        errors="ignore"
    )

    # State spatial join
    points = gpd.sjoin(
        points,
        states[["NAME", "STUSPS", "geometry"]],
        how="left",
        predicate="within"
    )

    points = points.rename(
        columns={
            "NAME": f"{prefix}_State",
            "STUSPS": f"{prefix}_State_Code"
        }
    )

    points = points.drop(
        columns=["index_right"],
        errors="ignore"
    )

    # DMA spatial join
    points = gpd.sjoin(
        points,
        dma[[dma_name_column, "geometry"]],
        how="left",
        predicate="within"
    )

    points = points.rename(
        columns={
            dma_name_column: f"{prefix}_DMA"
        }
    )

    points = points.drop(
        columns=["index_right", "geometry"],
        errors="ignore"
    )

    return pd.DataFrame(points)


# --------------------------------------------------
# 6. Enrich all three location types
# --------------------------------------------------

df = enrich_location(
    df,
    "Home_Latitude",
    "Home_Longitude",
    "Home"
)

df = enrich_location(
    df,
    "Work_Latitude",
    "Work_Longitude",
    "Work"
)

df = enrich_location(
    df,
    "Destination_Latitude",
    "Destination_Longitude",
    "Destination"
)


# --------------------------------------------------
# 7. Mark theft/fraud records
# --------------------------------------------------

df["Theft_Case"] = df["Fraud_Label"].apply(
    lambda value: 1
    if str(value).strip().lower() == "yes"
    else 0
)


# --------------------------------------------------
# 8. Build updated destination leaderboard
# --------------------------------------------------

leaderboard = (
    df[df["Theft_Case"] == 1]
    .groupby(
        [
            "Home_County",
            "Home_State_Code",
            "Home_DMA",
            "Destination_County",
            "Destination_State_Code",
            "Destination_DMA",
            "Destination_City_State"
        ],
        dropna=False
    )
    .agg(
        Theft_Cases=("Theft_Case", "sum"),
        Total_Stolen_Amount=("Transaction_Amount", "sum"),
        Average_Stolen_Amount=("Transaction_Amount", "mean")
    )
    .reset_index()
    .sort_values(
        "Theft_Cases",
        ascending=False
    )
)

leaderboard["Total_Stolen_Amount"] = (
    leaderboard["Total_Stolen_Amount"].round(2)
)

leaderboard["Average_Stolen_Amount"] = (
    leaderboard["Average_Stolen_Amount"].round(2)
)


# --------------------------------------------------
# 9. Save the completed files
# --------------------------------------------------

df.to_csv(
    "transactions_geo_enriched.csv",
    index=False
)

df.to_excel(
    "transactions_geo_enriched.xlsx",
    index=False
)

leaderboard.to_csv(
    "theft_destination_leaderboard.csv",
    index=False
)

leaderboard.to_excel(
    "theft_destination_leaderboard.xlsx",
    index=False
)


# --------------------------------------------------
# 10. Show results
# --------------------------------------------------

print()
print("DONE!")
print("Created transactions_geo_enriched.csv")
print("Created transactions_geo_enriched.xlsx")
print("Created theft_destination_leaderboard.csv")
print("Created theft_destination_leaderboard.xlsx")

print()
print("New DMA columns:")
print("Home_DMA")
print("Work_DMA")
print("Destination_DMA")

print()
print("Top theft routes:")
print(leaderboard.head(10))