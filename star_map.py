from skyfield.api import Star, load, wgs84
from skyfield.data import hipparcos
from datetime import datetime
from zoneinfo import ZoneInfo
import matplotlib.pyplot as plt
import numpy as np


constellations = {
    "Orion": [
        (27989, 25336),  # Betelgeuse - Bellatrix (shoulders)
        (25336, 25930),  # Bellatrix - Mintaka
        (25930, 26311),  # Mintaka - Alnilam (belt)
        (26311, 26727),  # Alnilam - Alnitak (belt)
        (26727, 27366),  # Alnitak - Saiph
        (27366, 24436),  # Saiph - Rigel
        (24436, 25930),  # Rigel - Mintaka
        (27989, 26727),  # Betelgeuse - Alnitak
    ],
    "Big Dipper": [
        (54061, 53910),  # Dubhe - Merak
        (53910, 58001),  # Merak - Phecda
        (58001, 59774),  # Phecda - Megrez
        (59774, 54061),  # Megrez - Dubhe (closes the bowl)
        (59774, 62956),  # Megrez - Alioth (handle starts)
        (62956, 65378),  # Alioth - Mizar
        (65378, 67301),  # Mizar - Alkaid
    ],
    "Cassiopeia": [
        (746, 3179),    # Caph - Shedar
        (3179, 4427),   # Shedar - Tsih
        (4427, 6686),   # Tsih - Ruchbah
        (6686, 8886),   # Ruchbah - Segin
    ],
}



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
hour = int(input("Hour, 24hr format, YOUR local time (e.g., 20 for 8 PM): "))
minute = int(input("Minute: "))


while True:
    timezone_name = input("Your timezone (e.g., Asia/Kolkata, America/New_York, Europe/London): ")
    try:
        local_dt = datetime(year, month, day, hour, minute, tzinfo=ZoneInfo(timezone_name))
        break
    except Exception:
        print("That timezone name wasn't recognized. Please try again (check spelling/capitalization).")

utc_dt = local_dt.astimezone(ZoneInfo("UTC"))

location = wgs84.latlon(latitude, longitude)
t = ts.utc(utc_dt.year, utc_dt.month, utc_dt.day, utc_dt.hour, utc_dt.minute)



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


ax.set_xticklabels(['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'])


ax.set_yticklabels([])


ax.tick_params(colors='white')
ax.grid(color='gray', alpha=0.4)

for constellation_name, star_pairs in constellations.items():
    for hip1, hip2 in star_pairs:
        if hip1 in stars_df.index and hip2 in stars_df.index:
            star1 = stars_df.loc[hip1]
            star2 = stars_df.loc[hip2]
            if star1['alt'] > 0 and star2['alt'] > 0:
                az_line = np.radians([star1['az'], star2['az']])
                radius_line = [90 - star1['alt'], 90 - star2['alt']]
                ax.plot(az_line, radius_line, color='cyan', linewidth=1)


named_stars = {
    27989: "Betelgeuse",
    24436: "Rigel",
    54061: "Dubhe",
    746: "Caph",
}

for hip, name in named_stars.items():
    if hip in visible.index:
        star = visible.loc[hip]
        az_point = np.radians(star['az'])
        radius_point = 90 - star['alt']
        ax.text(az_point, radius_point - 3, name,
                 color='yellow', fontsize=11, fontweight='bold',
                 ha='center', va='bottom')



fig.patch.set_facecolor('black')
plt.title(f"Night Sky — {day}/{month}/{year}, {hour:02d}:{minute:02d} {timezone_name}\nLat: {latitude}, Lon: {longitude}",
          color='white', pad=20)

plt.tight_layout()
plt.savefig('star_map.png', facecolor='black', dpi=150)
plt.show()

print("Saved as star_map.png")