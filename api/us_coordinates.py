"""
Pre-computed coordinates for US state capitals and major cities.
This provides fast approximate geocoding without API calls.
"""

# State capitals and major cities coordinates - (latitude, longitude)
US_CITY_COORDS = {
    # Alabama
    ("birmingham", "al"): (33.5207, -86.8025),
    ("montgomery", "al"): (32.3668, -86.3000),
    ("mobile", "al"): (30.6954, -88.0399),
    ("huntsville", "al"): (34.7304, -86.5861),
    
    # Alaska
    ("anchorage", "ak"): (61.2181, -149.9003),
    ("fairbanks", "ak"): (64.8378, -147.7164),
    
    # Arizona
    ("phoenix", "az"): (33.4484, -112.0740),
    ("tucson", "az"): (32.2226, -110.9747),
    ("gila bend", "az"): (32.9478, -112.7166),
    ("flagstaff", "az"): (35.1983, -111.6513),
    
    # Arkansas
    ("little rock", "ar"): (34.7465, -92.2896),
    ("fort smith", "ar"): (35.3859, -94.3985),
    ("fayetteville", "ar"): (36.0626, -94.1574),
    
    # California
    ("los angeles", "ca"): (34.0522, -118.2437),
    ("san francisco", "ca"): (37.7749, -122.4194),
    ("san diego", "ca"): (32.7157, -117.1611),
    ("sacramento", "ca"): (38.5816, -121.4944),
    ("fresno", "ca"): (36.7378, -119.7871),
    ("bakersfield", "ca"): (35.3733, -119.0187),
    
    # Colorado
    ("denver", "co"): (39.7392, -104.9903),
    ("colorado springs", "co"): (38.8339, -104.8214),
    ("montrose", "co"): (38.4783, -107.8762),
    ("dumont", "co"): (39.7533, -105.6403),
    
    # Connecticut
    ("hartford", "ct"): (41.7658, -72.6734),
    ("new haven", "ct"): (41.3083, -72.9279),
    
    # Delaware
    ("dover", "de"): (39.1582, -75.5244),
    ("wilmington", "de"): (39.7391, -75.5398),
    ("new castle", "de"): (39.6620, -75.5663),
    ("laurel", "de"): (38.5565, -75.5713),
    
    # Florida
    ("miami", "fl"): (25.7617, -80.1918),
    ("orlando", "fl"): (28.5383, -81.3792),
    ("tampa", "fl"): (27.9506, -82.4572),
    ("jacksonville", "fl"): (30.3322, -81.6557),
    ("ellenton", "fl"): (27.5217, -82.5276),
    
    # Georgia
    ("atlanta", "ga"): (33.7490, -84.3880),
    ("savannah", "ga"): (32.0809, -81.0912),
    ("augusta", "ga"): (33.4735, -82.0105),
    ("crawfordville", "ga"): (33.5540, -82.8943),
    
    # Hawaii
    ("honolulu", "hi"): (21.3069, -157.8583),
    
    # Idaho
    ("boise", "id"): (43.6150, -116.2023),
    ("nampa", "id"): (43.5407, -116.5635),
    
    # Illinois
    ("chicago", "il"): (41.8781, -87.6298),
    ("springfield", "il"): (39.7817, -89.6501),
    ("rockford", "il"): (42.2711, -89.0940),
    
    # Indiana
    ("indianapolis", "in"): (39.7684, -86.1581),
    ("fort wayne", "in"): (41.0793, -85.1394),
    ("seymour", "in"): (38.9592, -85.8903),
    
    # Iowa
    ("des moines", "ia"): (41.5868, -93.6250),
    ("council bluffs", "ia"): (41.2619, -95.8608),
    ("cedar rapids", "ia"): (41.9779, -91.6656),
    
    # Kansas
    ("topeka", "ks"): (39.0473, -95.6752),
    ("wichita", "ks"): (37.6872, -97.3301),
    ("kansas city", "ks"): (39.1142, -94.6275),
    
    # Kentucky
    ("louisville", "ky"): (38.2527, -85.7585),
    ("lexington", "ky"): (38.0406, -84.5037),
    ("frankfort", "ky"): (38.2009, -84.8733),
    
    # Louisiana
    ("new orleans", "la"): (29.9511, -90.0715),
    ("baton rouge", "la"): (30.4515, -91.1871),
    ("shreveport", "la"): (32.5252, -93.7502),
    
    # Maine
    ("portland", "me"): (43.6591, -70.2568),
    ("augusta", "me"): (44.3106, -69.7795),
    
    # Maryland
    ("baltimore", "md"): (39.2904, -76.6122),
    ("annapolis", "md"): (38.9784, -76.4922),
    
    # Massachusetts
    ("boston", "ma"): (42.3601, -71.0589),
    ("worcester", "ma"): (42.2626, -71.8023),
    ("springfield", "ma"): (42.1015, -72.5898),
    
    # Michigan
    ("detroit", "mi"): (42.3314, -83.0458),
    ("grand rapids", "mi"): (42.9634, -85.6681),
    ("lansing", "mi"): (42.7325, -84.5555),
    ("bridgeport", "mi"): (43.3586, -83.8855),
    
    # Minnesota
    ("minneapolis", "mn"): (44.9778, -93.2650),
    ("st paul", "mn"): (44.9537, -93.0900),
    ("rochester", "mn"): (44.0121, -92.4802),
    
    # Mississippi
    ("jackson", "ms"): (32.2988, -90.1848),
    ("gulfport", "ms"): (30.3674, -89.0928),
    ("biloxi", "ms"): (30.3960, -88.8853),
    
    # Missouri
    ("kansas city", "mo"): (39.0997, -94.5786),
    ("st louis", "mo"): (38.6270, -90.1994),
    ("springfield", "mo"): (37.2090, -93.2923),
    
    # Montana
    ("billings", "mt"): (45.7833, -108.5007),
    ("helena", "mt"): (46.5891, -112.0391),
    ("missoula", "mt"): (46.8721, -114.0001),
    
    # Nebraska
    ("omaha", "ne"): (41.2565, -95.9345),
    ("lincoln", "ne"): (40.8258, -96.6852),
    
    # Nevada
    ("las vegas", "nv"): (36.1699, -115.1398),
    ("reno", "nv"): (39.5296, -119.8138),
    ("carson city", "nv"): (39.1638, -119.7674),
    
    # New Hampshire
    ("manchester", "nh"): (42.9956, -71.4548),
    ("concord", "nh"): (43.2081, -71.5376),
    
    # New Jersey
    ("newark", "nj"): (40.7357, -74.1724),
    ("jersey city", "nj"): (40.7282, -74.0776),
    ("trenton", "nj"): (40.2206, -74.7597),
    ("columbia", "nj"): (40.9262, -75.0879),
    
    # New Mexico
    ("albuquerque", "nm"): (35.0844, -106.6504),
    ("santa fe", "nm"): (35.6870, -105.9378),
    ("las cruces", "nm"): (32.3199, -106.7637),
    
    # New York
    ("new york", "ny"): (40.7128, -74.0060),
    ("buffalo", "ny"): (42.8864, -78.8784),
    ("albany", "ny"): (42.6526, -73.7562),
    ("rochester", "ny"): (43.1566, -77.6088),
    ("syracuse", "ny"): (43.0481, -76.1474),
    
    # North Carolina
    ("charlotte", "nc"): (35.2271, -80.8431),
    ("raleigh", "nc"): (35.7796, -78.6382),
    ("greensboro", "nc"): (36.0726, -79.7920),
    
    # North Dakota
    ("fargo", "nd"): (46.8772, -96.7898),
    ("bismarck", "nd"): (46.8083, -100.7837),
    ("sterling", "nd"): (46.8172, -99.8332),
    
    # Ohio
    ("columbus", "oh"): (39.9612, -82.9988),
    ("cleveland", "oh"): (41.4993, -81.6944),
    ("cincinnati", "oh"): (39.1031, -84.5120),
    ("toledo", "oh"): (41.6528, -83.5379),
    
    # Oklahoma
    ("oklahoma city", "ok"): (35.4676, -97.5164),
    ("tulsa", "ok"): (36.1540, -95.9928),
    ("big cabin", "ok"): (36.5387, -95.2236),
    
    # Oregon
    ("portland", "or"): (45.5152, -122.6784),
    ("salem", "or"): (44.9429, -123.0351),
    ("eugene", "or"): (44.0521, -123.0868),
    
    # Pennsylvania
    ("philadelphia", "pa"): (39.9526, -75.1652),
    ("pittsburgh", "pa"): (40.4406, -79.9959),
    ("harrisburg", "pa"): (40.2732, -76.8867),
    
    # Rhode Island
    ("providence", "ri"): (41.8240, -71.4128),
    
    # South Carolina
    ("columbia", "sc"): (34.0007, -81.0348),
    ("charleston", "sc"): (32.7765, -79.9311),
    ("greenville", "sc"): (34.8526, -82.3940),
    
    # South Dakota
    ("sioux falls", "sd"): (43.5446, -96.7311),
    ("rapid city", "sd"): (44.0805, -103.2310),
    ("pierre", "sd"): (44.3683, -100.3510),
    
    # Tennessee
    ("nashville", "tn"): (36.1627, -86.7816),
    ("memphis", "tn"): (35.1495, -90.0490),
    ("knoxville", "tn"): (35.9606, -83.9207),
    
    # Texas
    ("houston", "tx"): (29.7604, -95.3698),
    ("dallas", "tx"): (32.7767, -96.7970),
    ("austin", "tx"): (30.2672, -97.7431),
    ("san antonio", "tx"): (29.4241, -98.4936),
    ("fort worth", "tx"): (32.7555, -97.3308),
    ("el paso", "tx"): (31.7619, -106.4850),
    ("jarrell", "tx"): (30.8205, -97.6006),
    
    # Utah
    ("salt lake city", "ut"): (40.7608, -111.8910),
    ("provo", "ut"): (40.2338, -111.6585),
    
    # Vermont
    ("burlington", "vt"): (44.4759, -73.2121),
    ("montpelier", "vt"): (44.2601, -72.5754),
    
    # Virginia
    ("richmond", "va"): (37.5407, -77.4360),
    ("virginia beach", "va"): (36.8529, -75.9780),
    ("norfolk", "va"): (36.8508, -76.2859),
    ("mount jackson", "va"): (38.7451, -78.6411),
    
    # Washington
    ("seattle", "wa"): (47.6062, -122.3321),
    ("spokane", "wa"): (47.6588, -117.4260),
    ("tacoma", "wa"): (47.2529, -122.4443),
    
    # West Virginia
    ("charleston", "wv"): (38.3498, -81.6326),
    ("huntington", "wv"): (38.4192, -82.4452),
    
    # Wisconsin
    ("milwaukee", "wi"): (43.0389, -87.9065),
    ("madison", "wi"): (43.0731, -89.4012),
    ("green bay", "wi"): (44.5133, -88.0133),
    ("tomah", "wi"): (43.9860, -90.5040),
    
    # Wyoming
    ("cheyenne", "wy"): (41.1400, -104.8202),
    ("casper", "wy"): (42.8501, -106.3252),
}

# State center coordinates as fallback
STATE_CENTERS = {
    "al": (32.806671, -86.791130),
    "ak": (61.370716, -152.404419),
    "az": (33.729759, -111.431221),
    "ar": (34.969704, -92.373123),
    "ca": (36.116203, -119.681564),
    "co": (39.059811, -105.311104),
    "ct": (41.597782, -72.755371),
    "de": (39.318523, -75.507141),
    "fl": (27.766279, -81.686783),
    "ga": (33.040619, -83.643074),
    "hi": (21.094318, -157.498337),
    "id": (44.240459, -114.478828),
    "il": (40.349457, -88.986137),
    "in": (39.849426, -86.258278),
    "ia": (42.011539, -93.210526),
    "ks": (38.526600, -96.726486),
    "ky": (37.668140, -84.670067),
    "la": (31.169546, -91.867805),
    "me": (44.693947, -69.381927),
    "md": (39.063946, -76.802101),
    "ma": (42.230171, -71.530106),
    "mi": (43.326618, -84.536095),
    "mn": (45.694454, -93.900192),
    "ms": (32.741646, -89.678696),
    "mo": (38.456085, -92.288368),
    "mt": (46.921925, -110.454353),
    "ne": (41.125370, -98.268082),
    "nv": (38.313515, -117.055374),
    "nh": (43.452492, -71.563896),
    "nj": (40.298904, -74.521011),
    "nm": (34.840515, -106.248482),
    "ny": (42.165726, -74.948051),
    "nc": (35.630066, -79.806419),
    "nd": (47.528912, -99.784012),
    "oh": (40.388783, -82.764915),
    "ok": (35.565342, -96.928917),
    "or": (44.572021, -122.070938),
    "pa": (40.590752, -77.209755),
    "ri": (41.680893, -71.511780),
    "sc": (33.856892, -80.945007),
    "sd": (44.299782, -99.438828),
    "tn": (35.747845, -86.692345),
    "tx": (31.054487, -97.563461),
    "ut": (40.150032, -111.862434),
    "vt": (44.045876, -72.710686),
    "va": (37.769337, -78.169968),
    "wa": (47.400902, -121.490494),
    "wv": (38.491226, -80.954456),
    "wi": (44.268543, -89.616508),
    "wy": (42.755966, -107.302490),
}


def get_coordinates(city: str, state: str):
    """
    Get coordinates for a city, state pair using pre-computed data.
    
    Args:
        city: City name
        state: State abbreviation
        
    Returns:
        Tuple of (latitude, longitude) or None
    """
    city_key = city.lower().strip()
    state_key = state.lower().strip()
    
    # Try exact city match
    if (city_key, state_key) in US_CITY_COORDS:
        return US_CITY_COORDS[(city_key, state_key)]
    
    # Try partial city match
    for (c, s), coords in US_CITY_COORDS.items():
        if s == state_key and (city_key in c or c in city_key):
            return coords
    
    # Fall back to state center
    if state_key in STATE_CENTERS:
        return STATE_CENTERS[state_key]
    
    return None
