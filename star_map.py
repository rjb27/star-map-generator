from skyfield.api import Star, load, wgs84
from skyfield.data import hipparcos
import matplotlib.pyplot as plt
import numpy as np

print("Loading star catalog...")
ts = load.timescale()
with load.open(hipparcos.URL) as f:
    stars_df = hipparcos.load_dataframe(f)
print(f"Loaded {len(stars_df)} stars")

stars_df = stars_df[stars_df['magnitude'] <= 5]
stars_df = stars_df.dropna(subset=['ra_hours', 'dec_degrees', 'parallax_mas'])
print(f"Kept {len(stars_df)} bright, valid stars")



latitude = float(input("Latitude (e.g., 22.7196 for Indore): "))
longitude = float(input("Longitude (e.g., 75.8577 for Indore): "))
year = int(input("Year (e.g., 2026): "))
month = int(input("Month (1-12): "))
day = int(input("Day: "))
hour = int(input("Hour in UTC, 24hr format (e.g., 14): "))
minute = int(input("Minute: "))

location = wgs84.latlon(latitude, longitude)
t = ts.utc(year, month, day, hour, minute)


print("Loading ephemeris data...")
eph = load('de421.bsp')
earth = eph['earth']
observer = earth + location


star_positions = Star.from_dataframe(stars_df)
astrometric = observer.at(t).observe(star_positions)
alt, az, distance = astrometric.apparent().altaz()

stars_df['alt'] = alt.degrees
stars_df['az'] = az.degrees



visible = stars_df[stars_df['alt'] > 0]
print(f"{len(visible)} stars visible above the horizon")


az_radians = np.radians(visible['az'])
radius = 90 - visible['alt']

fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(111, projection='polar')
ax.scatter(az_radians, radius, s=10, c='white')

ax.set_facecolor('black')
ax.set_theta_zero_location('N')
ax.set_theta_direction(-1)
ax.set_ylim(0, 90)

plt.savefig('star_map.png', facecolor='black')
plt.show()

print("Saved as star_map.png")