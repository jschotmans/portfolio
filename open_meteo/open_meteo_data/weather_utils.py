#!/usr/bin/env

# dictionary storing the weather codes from WMO
weather_codes = {
# 00-19: No precipitation, fog, duststorm, etc. at the station
0: "Cloud development not observed or not observable",
1: "Clouds generally dissolving or becoming less developed",
2: "State of sky on the whole unchanged",
3: "Clouds generally forming or developing",
4: "Visibility reduced by smoke (fires, industrial or volcanic)",
5: "Haze",
6: "Widespread dust in suspension in the air",
7: "Dust or sand raised by wind",
8: "Well developed dust whirl(s) or sand whirl(s)",
9: "Duststorm or sandstorm within sight",
10: "Mist",
11: "Patches of shallow fog or ice fog",
12: "More or less continuous shallow fog or ice fog",
13: "Lightning visible, no thunder heard",
14: "Precipitation within sight, not reaching the ground",
15: "Precipitation within sight, reaching ground, distant (> 5 km)",
16: "Precipitation within sight, reaching ground, near but not at station",
17: "Thunderstorm, but no precipitation at time of observation",
18: "Squalls at or within sight of the station",
19: "Funnel cloud(s) (Tornado or water-spout)",

# 20-29: Precipitation, fog or thunderstorm during the preceding hour
20: "Drizzle or snow grains (not falling as showers)",
21: "Rain (not falling as showers)",
22: "Snow (not falling as showers)",
23: "Rain and snow or ice pellets (not falling as showers)",
24: "Freezing drizzle or freezing rain (not falling as showers)",
25: "Shower(s) of rain",
26: "Shower(s) of snow, or of rain and snow",
27: "Shower(s) of hail, or of rain and hail",
28: "Fog or ice fog",
29: "Thunderstorm (with or without precipitation)",

# 30-39: Duststorm, sandstorm, drifting or blowing snow
30: "Slight or moderate duststorm/sandstorm (decreased during past hour)",
31: "Slight or moderate duststorm/sandstorm (no change during past hour)",
32: "Slight or moderate duststorm/sandstorm (begun or increased during past hour)",
33: "Severe duststorm/sandstorm (decreased during past hour)",
34: "Severe duststorm/sandstorm (no change during past hour)",
35: "Severe duststorm/sandstorm (begun or increased during past hour)",
36: "Slight or moderate blowing snow (generally low)",
37: "Heavy drifting snow (generally low)",
38: "Slight or moderate blowing snow (generally high)",
39: "Heavy drifting snow (generally high)",

# 40-49: Fog or ice fog at the time of observation
40: "Fog/ice fog at a distance",
41: "Fog/ice fog in patches",
42: "Fog/ice fog, sky visible (thinner during past hour)",
43: "Fog/ice fog, sky invisible (thinner during past hour)",
44: "Fog/ice fog, sky visible (no change during past hour)",
45: "Fog/ice fog, sky invisible (no change during past hour)",
46: "Fog/ice fog, sky visible (thicker during past hour)",
47: "Fog/ice fog, sky invisible (thicker during past hour)",
48: "Fog, depositing rime, sky visible",
49: "Fog, depositing rime, sky invisible",

# 50-59: Drizzle
50: "Drizzle, not freezing, intermittent (slight)",
51: "Drizzle, not freezing, continuous (slight)",
52: "Drizzle, not freezing, intermittent (moderate)",
53: "Drizzle, not freezing, continuous (moderate)",
54: "Drizzle, not freezing, intermittent (heavy)",
55: "Drizzle, not freezing, continuous (heavy)",
56: "Drizzle, freezing, slight",
57: "Drizzle, freezing, moderate or heavy",
58: "Drizzle and rain, slight",
59: "Drizzle and rain, moderate or heavy",

# 60-69: Rain
60: "Rain, not freezing, intermittent (slight)",
61: "Rain, not freezing, continuous (slight)",
62: "Rain, not freezing, intermittent (moderate)",
63: "Rain, not freezing, continuous (moderate)",
64: "Rain, not freezing, intermittent (heavy)",
65: "Rain, not freezing, continuous (heavy)",
66: "Rain, freezing, slight",
67: "Rain, freezing, moderate or heavy",
68: "Rain or drizzle and snow, slight",
69: "Rain or drizzle and snow, moderate or heavy",

# 70-79: Solid precipitation not in showers
70: "Intermittent fall of snowflakes (slight)",
71: "Continuous fall of snowflakes (slight)",
72: "Intermittent fall of snowflakes (moderate)",
73: "Continuous fall of snowflakes (moderate)",
74: "Intermittent fall of snowflakes (heavy)",
75: "Continuous fall of snowflakes (heavy)",
76: "Diamond dust (with or without fog)",
77: "Snow grains (with or without fog)",
78: "Isolated star-like snow crystals (with or without fog)",
79: "Ice pellets",

# 80-99: Showery precipitation or thunderstorm
80: "Rain shower(s), slight",
81: "Rain shower(s), moderate or heavy",
82: "Rain shower(s), violent",
83: "Shower(s) of rain and snow mixed, slight",
84: "Shower(s) of rain and snow mixed, moderate or heavy",
85: "Snow shower(s), slight",
86: "Snow shower(s), moderate or heavy",
87: "Shower(s) of snow pellets or small hail, slight",
88: "Shower(s) of snow pellets or small hail, moderate or heavy",
89: "Shower(s) of hail, no thunder, slight",
90: "Shower(s) of hail, no thunder, moderate or heavy",
91: "Slight rain (thunderstorm during preceding hour)",
92: "Moderate or heavy rain (thunderstorm during preceding hour)",
93: "Slight snow, or rain/snow mixed or hail (thunderstorm during preceding hour)",
94: "Moderate or heavy snow, or rain/snow mixed or hail (thunderstorm during preceding hour)",
95: "Thunderstorm, slight or moderate, without hail",
96: "Thunderstorm, slight or moderate, with hail",
97: "Thunderstorm, heavy, without hail",
98: "Thunderstorm combined with duststorm or sandstorm",
99: "Thunderstorm, heavy, with hail"
}

#Convert the wind direction from integer to readable text (enhance readability)
def get_wind_direction_text(degrees):
    directions = [
        "north", "north-northeast", "northeast", "east-northeast",
        "east", "east-southeast", "southeast", "south-southeast",
        "south", "south-southwest", "southwest", "west-southwest",
        "west", "west-northwest", "northwest", "north-northwest"
    ]
    index = round(degrees / 22.5) % 16
    return directions[index]

