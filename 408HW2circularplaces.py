import geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon
import numpy as np
import matplotlib.pyplot as plt

'''
copilot LLM used for coding but the idea for locating circular shapes was my logic
LLM was specifically instructed not to suggest anything and to only provide code that carried out my logic
logic returns lowest average change in turning angle between consecutive vertices per polygon, 
while excluding any polygon that contains a 90‑degree turn, and keeping only those whose 
smoothness value is below 0.1.
this was because square polygons with 90 degree angles were being averaged down by the straight edges
im not in 508 but i did check it with Georgia data and confirmed my method works universally with this data type
alabama had 4
georgia had 47
every place was verified to be circular by setting the 
number in 'circleplaces' to the returned length of circular places
'''

# ---------------------------------------------------------
# Load shapefile
# ---------------------------------------------------------
shp_file = r"fullfilepath\cb_2024_13_place_500k.shp"
gdf = gpd.read_file(shp_file)

# ---------------------------------------------------------
# Quick inspector: print row + plot geometry
# ---------------------------------------------------------
def explore():
    print("\n--- Shapefile Info ---")
    print(gdf.info())
    print("\n--- First few rows ---")
    print(gdf.head())

    fig, ax = plt.subplots(figsize=(10,10))
    gdf.plot(ax=ax, edgecolor='black', facecolor='none')
    ax.set_title("Full Shapefile Overview")
    plt.show()
# ---------------------------------------------------------
# Pull boundary coordinates
# ---------------------------------------------------------
def get_coords(poly):
    return np.array(poly.exterior.coords)

# ---------------------------------------------------------
# Turning angles along boundary
# ---------------------------------------------------------
def turning_angles(coords):
    out = []
    for i in range(1, len(coords)-1):
        A = coords[i-1]
        B = coords[i]
        C = coords[i+1]

        v1 = B - A
        v2 = C - B

        n1 = v1 / np.linalg.norm(v1)
        n2 = v2 / np.linalg.norm(v2)

        dotp = np.clip(np.dot(n1, n2), -1, 1)
        ang = np.arccos(dotp)
        out.append(ang)

    return np.array(out)

# ---------------------------------------------------------
# Smoothness = mean absolute change in turning angle
# ---------------------------------------------------------
def smoothness(poly):
    coords = get_coords(poly)
    ang = turning_angles(coords)
    if len(ang) < 3:
        return np.inf
    return np.mean(np.abs(np.diff(ang)))

# ---------------------------------------------------------
# Filter out polygons with any right-angle behavior
# ---------------------------------------------------------
def has_90_degree_turn(poly, tol=3):
    ang = turning_angles(get_coords(poly))
    ang_deg = np.degrees(ang)
    return np.any(np.abs(ang_deg - 90) <= tol)

# ---------------------------------------------------------
# MAIN LOOP: smooth method
# ---------------------------------------------------------
smooth_scores = []
explore()

for idx, row in gdf.iterrows():
    geom = row.geometry

    # Use largest polygon if multipolygon
    if isinstance(geom, MultiPolygon):
        geom = max(geom.geoms, key=lambda p: p.area)

    if not isinstance(geom, Polygon):
        continue

    # Skip anything with a right-angle turn
    if has_90_degree_turn(geom):
        continue

    # Compute smoothness
    s = smoothness(geom)

    # Keep only the very smooth ones
    if s < 0.1:
        smooth_scores.append((idx, row["NAME"], s))

# Sort by smoothest
smooth_sorted = sorted(smooth_scores, key=lambda x: x[2])

print("\n=== Shapes passing smoothing method (where smoothness < 0.1, and no 90° turns) ===")
for idx, name, score in smooth_sorted[:10]:
    print(f"{name}: smoothness={score:.6f}")

print("\nCircular Places:", len(smooth_sorted))

# ---------------------------------------------------------
# Plot top 4 smooth
# ---------------------------------------------------------
circleplaces = smooth_sorted[:4]

for idx, name, score in circleplaces:
    fig, ax = plt.subplots(figsize=(6,6))
    gdf.iloc[idx:idx+1].plot(ax=ax, edgecolor='green', facecolor='none')
    ax.set_title(
        f"{name}\n"
        f"Smoothness={score:.6f}\n"
        f"(Smoothness: no 90° turns, smoothness < 0.1)"
    )
    plt.show()
    
    