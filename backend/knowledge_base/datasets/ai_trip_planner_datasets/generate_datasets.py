#!/usr/bin/env python3
"""AI Trip Planner - dataset generator (India-wide).

Produces 500 records for each of: buses, trains, flights, hotels, attractions,
as CSV and JSON. Seeded, so output is reproducible.
"""
import csv, json, math, os, random
from datetime import datetime, date, timedelta

random.seed(20261207)
N = 500
ROOT = os.path.dirname(os.path.abspath(__file__))
CSV_DIR, JSON_DIR = f"{ROOT}/csv", f"{ROOT}/json"
os.makedirs(CSV_DIR, exist_ok=True)
os.makedirs(JSON_DIR, exist_ok=True)

TODAY = date(2026, 12, 7)
def rand_date(lo=1, hi=60):
    return TODAY + timedelta(days=random.randint(lo, hi))

# ----------------------------------------------------------------- geography
ST = {"DL": "Delhi", "MH": "Maharashtra", "KA": "Karnataka", "TS": "Telangana", "TN": "Tamil Nadu",
      "WB": "West Bengal", "GJ": "Gujarat", "RJ": "Rajasthan", "GA": "Goa", "KL": "Kerala",
      "UP": "Uttar Pradesh", "BR": "Bihar", "AS": "Assam", "CH": "Chandigarh", "OD": "Odisha",
      "AP": "Andhra Pradesh", "MP": "Madhya Pradesh", "JK": "Jammu and Kashmir", "LA": "Ladakh",
      "PB": "Punjab", "UK": "Uttarakhand", "HP": "Himachal Pradesh", "JH": "Jharkhand",
      "CG": "Chhattisgarh", "SK": "Sikkim", "ML": "Meghalaya", "MN": "Manipur", "TR": "Tripura",
      "AN": "Andaman and Nicobar Islands", "PY": "Puducherry", "HR": "Haryana", "MZ": "Mizoram",
      "NL": "Nagaland", "AR": "Arunachal Pradesh", "LD": "Lakshadweep", "DD": "Dadra and Nagar Haveli and Daman and Diu"}
REGION = {}
for r, sts in {"south": "KA TN KL AP TS PY", "west": "MH GJ GA DD", "north": "DL PB CH HP UK JK LA RJ UP HR",
               "central": "MP CG", "east": "WB OD BR JH", "ne": "AS SK ML MN TR MZ NL AR", "isl": "AN LD"}.items():
    for s in sts.split():
        REGION[s] = r

# name, state, lat, lon, IATA, main rail code, cost factor, tags
# tags: M metro, H hill, B beach, D desert, S spiritual, R heritage, W wildlife, K backwaters
RAW = [
("Delhi","DL",28.6139,77.2090,"DEL","NDLS",1.2,"MR"),("Mumbai","MH",19.0760,72.8777,"BOM","CSMT",1.4,"MBR"),
("Bengaluru","KA",12.9716,77.5946,"BLR","SBC",1.2,"M"),("Hyderabad","TS",17.3850,78.4867,"HYD","SC",1.1,"MR"),
("Chennai","TN",13.0827,80.2707,"MAA","MAS",1.1,"MB"),("Kolkata","WB",22.5726,88.3639,"CCU","HWH",1.0,"MR"),
("Ahmedabad","GJ",23.0225,72.5714,"AMD","ADI",0.95,"R"),("Pune","MH",18.5204,73.8567,"PNQ","PUNE",1.05,""),
("Jaipur","RJ",26.9124,75.7873,"JAI","JP",1.0,"R"),("Goa","GA",15.4909,73.8278,"GOI","MAO",1.3,"B"),
("Kochi","KL",9.9312,76.2673,"COK","ERS",1.0,"BK"),("Thiruvananthapuram","KL",8.5241,76.9366,"TRV","TVC",0.95,"BS"),
("Lucknow","UP",26.8467,80.9462,"LKO","LKO",0.9,"R"),("Patna","BR",25.5941,85.1376,"PAT","PNBE",0.85,""),
("Guwahati","AS",26.1445,91.7362,"GAU","GHY",0.9,"S"),("Chandigarh","CH",30.7333,76.7794,"IXC","CDG",0.95,""),
("Bhubaneswar","OD",20.2961,85.8245,"BBI","BBS",0.9,"RS"),("Visakhapatnam","AP",17.6868,83.2185,"VTZ","VSKP",0.9,"B"),
("Vijayawada","AP",16.5062,80.6480,"VGA","BZA",0.8,"S"),("Madurai","TN",9.9252,78.1198,"IXM","MDU",0.8,"S"),
("Coimbatore","TN",11.0168,76.9558,"CJB","CBE",0.85,""),("Indore","MP",22.7196,75.8577,"IDR","INDB",0.85,""),
("Nagpur","MH",21.1458,79.0882,"NAG","NGP",0.85,""),("Bhopal","MP",23.2599,77.4126,"BHO","BPL",0.85,"R"),
("Srinagar","JK",34.0837,74.7973,"SXR",None,1.1,"HK"),("Jammu","JK",32.7266,74.8570,"IXJ","JAT",0.85,"S"),
("Katra","JK",32.9916,74.9455,None,"SVDK",0.9,"S"),("Leh","LA",34.1526,77.5771,"IXL",None,1.3,"HD"),
("Amritsar","PB",31.6340,74.8723,"ATQ","ASR",0.9,"S"),("Dehradun","UK",30.3165,78.0322,"DED","DDN",0.9,"H"),
("Rishikesh","UK",30.0869,78.2676,None,"RKSH",0.9,"S"),("Haridwar","UK",29.9457,78.1642,None,"HW",0.85,"S"),
("Varanasi","UP",25.3176,82.9739,"VNS","BSB",0.9,"SR"),("Agra","UP",27.1767,78.0081,"AGR","AGC",0.9,"R"),
("Udaipur","RJ",24.5854,73.7125,"UDR","UDZ",1.05,"R"),("Jodhpur","RJ",26.2389,73.0243,"JDH","JU",0.95,"RD"),
("Jaisalmer","RJ",26.9157,70.9083,"JSA","JSM",1.0,"RD"),("Bikaner","RJ",28.0229,73.3119,None,"BKN",0.85,"RD"),
("Ajmer","RJ",26.4499,74.6399,None,"AII",0.8,"S"),("Pushkar","RJ",26.4897,74.5511,None,None,0.9,"SD"),
("Mount Abu","RJ",24.5926,72.7156,None,"ABR",0.95,"H"),("Kota","RJ",25.2138,75.8648,None,"KOTA",0.75,""),
("Ranthambore","RJ",26.0173,76.5026,None,"SWM",1.1,"W"),("Mysuru","KA",12.2958,76.6394,None,"MYS",0.85,"R"),
("Mangaluru","KA",12.9141,74.8560,"IXE","MAQ",0.9,"B"),("Hampi","KA",15.3350,76.4600,None,"HPT",0.85,"R"),
("Madikeri","KA",12.4244,75.7382,None,None,0.95,"H"),("Kozhikode","KL",11.2588,75.7804,"CCJ","CLT",0.85,"B"),
("Alappuzha","KL",9.4981,76.3388,None,"ALLP",0.95,"K"),("Munnar","KL",10.0889,77.0595,None,None,1.0,"H"),
("Ooty","TN",11.4102,76.6950,None,"UAM",0.95,"H"),("Kodaikanal","TN",10.2381,77.4892,None,None,0.95,"H"),
("Puducherry","PY",11.9416,79.8083,None,None,0.95,"B"),("Mahabalipuram","TN",12.6269,80.1927,None,None,0.95,"BR"),
("Rameswaram","TN",9.2876,79.3129,None,"RMM",0.8,"S"),("Kanyakumari","TN",8.0883,77.5385,None,"CAPE",0.8,"BS"),
("Thanjavur","TN",10.7870,79.1378,None,"TJ",0.75,"R"),("Tiruchirappalli","TN",10.7905,78.7047,"TRZ","TPJ",0.8,"S"),
("Tirupati","AP",13.6288,79.4192,"TIR","TPTY",0.85,"S"),("Ranchi","JH",23.3441,85.3096,"IXR","RNC",0.8,""),
("Raipur","CG",21.2514,81.6296,"RPR","R",0.8,""),("Surat","GJ",21.1702,72.8311,"STV","ST",0.95,""),
("Vadodara","GJ",22.3072,73.1812,"BDQ","BRC",0.9,"R"),("Rajkot","GJ",22.3039,70.8022,"RAJ","RJT",0.85,""),
("Shimla","HP",31.1048,77.1734,None,"SML",1.0,"H"),("Manali","HP",32.2396,77.1887,None,None,1.1,"H"),
("Dharamshala","HP",32.2190,76.3234,"DHM",None,0.95,"H"),("Mussoorie","UK",30.4598,78.0664,None,None,1.0,"H"),
("Nainital","UK",29.3919,79.4542,None,None,1.0,"H"),("Darjeeling","WB",27.0360,88.2627,None,None,1.0,"H"),
("Siliguri","WB",26.7271,88.3953,"IXB","NJP",0.85,""),("Gangtok","SK",27.3389,88.6065,None,None,1.0,"H"),
("Shillong","ML",25.5788,91.8933,None,None,0.9,"H"),("Kaziranga","AS",26.5775,93.1711,None,None,1.0,"W"),
("Dibrugarh","AS",27.4728,94.9120,"DIB","DBRG",0.8,""),("Imphal","MN",24.8170,93.9368,"IMF",None,0.85,""),
("Agartala","TR",23.8315,91.2868,"IXA","AGTL",0.8,""),("Port Blair","AN",11.6234,92.7265,"IXZ",None,1.2,"B"),
("Aurangabad","MH",19.8762,75.3433,"IXU","AWB",0.85,"R"),("Nashik","MH",19.9975,73.7898,"ISK","NK",0.85,"S"),
("Shirdi","MH",19.7645,74.4764,"SAG","SNSI",0.85,"S"),("Lonavala","MH",18.7546,73.4062,None,"LNL",1.0,"H"),
("Gwalior","MP",26.2183,78.1828,"GWL","GWL",0.8,"R"),("Khajuraho","MP",24.8318,79.9199,"HJR","KURJ",0.9,"R"),
("Jabalpur","MP",23.1815,79.9864,"JLR","JBP",0.8,""),("Ujjain","MP",23.1765,75.7885,None,"UJN",0.8,"S"),
("Kanpur","UP",26.4499,80.3319,None,"CNB",0.8,""),("Prayagraj","UP",25.4358,81.8463,"IXD","PRYJ",0.8,"S"),
("Ayodhya","UP",26.7922,82.1998,"AYJ","AY",0.9,"S"),("Gaya","BR",24.7914,85.0002,"GAY","GAYA",0.8,"S"),
("Puri","OD",19.8135,85.8312,None,"PURI",0.9,"BS"),
("Gurugram","HR",28.4595,77.0266,None,"GGN",1.15,""),("Kurukshetra","HR",29.9695,76.8783,None,"KKDE",0.8,"S"),
("Aizawl","MZ",23.7271,92.7176,"AJL",None,0.9,"H"),("Dimapur","NL",25.9063,93.7276,"DMU","DMV",0.8,""),
("Kohima","NL",25.6751,94.1086,None,None,0.9,"H"),("Tawang","AR",27.5859,91.8594,None,None,1.0,"H"),
("Agatti","LD",10.8574,72.1769,"AGX",None,1.4,"B"),("Diu","DD",20.7144,70.9874,"DIU",None,0.95,"B"),
]
CITIES, CITY = [], {}
for n, st, lat, lon, iata, rail, cost, tags in RAW:
    c = dict(name=n, st=st, state=ST[st], lat=lat, lon=lon, iata=iata, rail=rail, cost=cost, tags=tags,
             region=REGION[st])
    c["w"] = 4.0 if "M" in tags else (3.0 if tags else 1.5)
    CITIES.append(c)
    CITY[n] = c

def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))

AIRPORT_NAMES = {
 "DEL": "Indira Gandhi International Airport", "BOM": "Chhatrapati Shivaji Maharaj International Airport",
 "BLR": "Kempegowda International Airport", "HYD": "Rajiv Gandhi International Airport",
 "MAA": "Chennai International Airport", "CCU": "Netaji Subhas Chandra Bose International Airport",
 "AMD": "Sardar Vallabhbhai Patel International Airport", "PNQ": "Pune Airport",
 "JAI": "Jaipur International Airport", "GOI": "Dabolim Airport", "COK": "Cochin International Airport",
 "TRV": "Trivandrum International Airport", "LKO": "Chaudhary Charan Singh International Airport",
 "PAT": "Jay Prakash Narayan International Airport", "GAU": "Lokpriya Gopinath Bordoloi International Airport",
 "IXC": "Chandigarh International Airport", "BBI": "Biju Patnaik International Airport",
 "VTZ": "Visakhapatnam Airport", "SXR": "Sheikh ul-Alam International Airport", "IXL": "Kushok Bakula Rimpochee Airport",
 "ATQ": "Sri Guru Ram Dass Jee International Airport", "DED": "Jolly Grant Airport", "VNS": "Lal Bahadur Shastri International Airport",
 "IXB": "Bagdogra Airport", "IXZ": "Veer Savarkar International Airport", "IXE": "Mangaluru International Airport",
 "CCJ": "Calicut International Airport", "IDR": "Devi Ahilya Bai Holkar Airport", "UDR": "Maharana Pratap Airport",
 "AYJ": "Maharishi Valmiki International Airport", "IXU": "Chhatrapati Sambhajinagar Airport", "SAG": "Shirdi Airport",
 "AJL": "Lengpui Airport", "DMU": "Dimapur Airport", "AGX": "Agatti Airport", "DIU": "Diu Airport",
 "NAG": "Dr. Babasaheb Ambedkar International Airport", "BHO": "Raja Bhoj Airport", "IXR": "Birsa Munda Airport",
 "RPR": "Swami Vivekananda Airport", "STV": "Surat Airport", "BDQ": "Vadodara Airport", "TIR": "Tirupati Airport",
}
STATION_NAMES = {
 "NDLS": "New Delhi", "NZM": "Hazrat Nizamuddin", "CSMT": "Chhatrapati Shivaji Maharaj Terminus", "BCT": "Mumbai Central",
 "LTT": "Lokmanya Tilak Terminus", "SBC": "KSR Bengaluru City Jn", "YPR": "Yesvantpur Jn", "SC": "Secunderabad Jn",
 "HYB": "Hyderabad Deccan (Nampally)", "MAS": "Chennai Central", "HWH": "Howrah Jn", "SDAH": "Sealdah", "ADI": "Ahmedabad Jn",
 "PUNE": "Pune Jn", "JP": "Jaipur Jn", "MAO": "Madgaon Jn", "ERS": "Ernakulam Jn", "TVC": "Thiruvananthapuram Central",
 "LKO": "Lucknow Charbagh", "PNBE": "Patna Jn", "GHY": "Guwahati", "CDG": "Chandigarh", "BBS": "Bhubaneswar",
 "VSKP": "Visakhapatnam Jn", "BZA": "Vijayawada Jn", "MDU": "Madurai Jn", "CBE": "Coimbatore Jn", "INDB": "Indore Jn",
 "NGP": "Nagpur Jn", "BPL": "Bhopal Jn", "JAT": "Jammu Tawi", "SVDK": "Shri Mata Vaishno Devi Katra", "ASR": "Amritsar Jn",
 "DDN": "Dehradun", "RKSH": "Yog Nagari Rishikesh", "HW": "Haridwar Jn", "BSB": "Varanasi Jn", "AGC": "Agra Cantt",
 "UDZ": "Udaipur City", "JU": "Jodhpur Jn", "JSM": "Jaisalmer", "BKN": "Bikaner Jn", "AII": "Ajmer Jn", "ABR": "Abu Road",
 "KOTA": "Kota Jn", "SWM": "Sawai Madhopur Jn", "MYS": "Mysuru Jn", "MAQ": "Mangaluru Central", "HPT": "Hosapete Jn",
 "CLT": "Kozhikode", "ALLP": "Alappuzha", "UAM": "Udagamandalam", "RMM": "Rameswaram", "CAPE": "Kanniyakumari",
 "TJ": "Thanjavur Jn", "TPJ": "Tiruchirappalli Jn", "TPTY": "Tirupati", "RNC": "Ranchi Jn", "R": "Raipur Jn", "ST": "Surat",
 "BRC": "Vadodara Jn", "RJT": "Rajkot Jn", "SML": "Shimla", "NJP": "New Jalpaiguri Jn", "DBRG": "Dibrugarh",
 "AGTL": "Agartala", "AWB": "Chhatrapati Sambhajinagar", "NK": "Nashik Road", "SNSI": "Sainagar Shirdi", "LNL": "Lonavala",
 "GWL": "Gwalior Jn", "KURJ": "Khajuraho", "JBP": "Jabalpur Jn", "UJN": "Ujjain Jn", "CNB": "Kanpur Central",
 "PRYJ": "Prayagraj Jn", "AY": "Ayodhya Dham Jn", "GAYA": "Gaya Jn", "PURI": "Puri", "GGN": "Gurugram", "KKDE": "Kurukshetra Jn", "DMV": "Dimapur",
}
EXTRA_STATIONS = {"NZM": "Delhi", "BCT": "Mumbai", "LTT": "Mumbai", "YPR": "Bengaluru", "HYB": "Hyderabad", "SDAH": "Kolkata"}
STN = {}   # code -> (city dict, name)
for c in CITIES:
    if c["rail"]:
        STN[c["rail"]] = (c, STATION_NAMES.get(c["rail"], f"{c['name']} Jn"))
for code, cn in EXTRA_STATIONS.items():
    STN[code] = (CITY[cn], STATION_NAMES[code])

AIR = [c for c in CITIES if c["iata"]]
for c in CITIES:      # nearest airport / station (by straight line, shown as road km)
    a = min(AIR, key=lambda x: hav(c, x))
    c["near_air"], c["near_air_km"] = a["iata"], round(hav(c, a) * 1.3)
    rl = [x for x in CITIES if x["rail"]]
    r = min(rl, key=lambda x: hav(c, x))
    c["near_rail"], c["near_rail_km"] = r["rail"], round(hav(c, r) * 1.3)

AREAS = {
"Delhi": "Connaught Place|Karol Bagh|Paharganj|Aerocity|Saket|Chandni Chowk|Dwarka|Vasant Kunj",
"Mumbai": "Colaba|Bandra West|Andheri East|Juhu|Powai|Nariman Point|Lower Parel|Vashi",
"Bengaluru": "MG Road|Indiranagar|Koramangala|Whitefield|Electronic City|Hebbal|Majestic",
"Hyderabad": "Banjara Hills|HITEC City|Secunderabad|Jubilee Hills|Gachibowli|Begumpet|Abids",
"Chennai": "T Nagar|Egmore|Anna Salai|OMR|Adyar|Mylapore|Guindy",
"Kolkata": "Park Street|Salt Lake|New Town|Esplanade|Howrah|Ballygunge",
"Ahmedabad": "CG Road|Navrangpura|SG Highway|Paldi|Ashram Road",
"Pune": "Koregaon Park|Shivajinagar|Hinjewadi|Kothrud|Viman Nagar|Swargate",
"Jaipur": "C-Scheme|MI Road|Malviya Nagar|Bani Park|Amer Road|Vaishali Nagar",
"Goa": "Calangute|Baga|Panjim|Candolim|Anjuna|Colva|Palolem|Vagator",
"Kochi": "Fort Kochi|MG Road|Marine Drive|Edappally|Kakkanad",
"Thiruvananthapuram": "Kowdiar|Technopark|East Fort|Vazhuthacaud|Kovalam",
"Lucknow": "Hazratganj|Gomti Nagar|Charbagh|Aminabad", "Patna": "Boring Road|Fraser Road|Kankarbagh|Gandhi Maidan",
"Guwahati": "Paltan Bazaar|GS Road|Zoo Road|Beltola", "Chandigarh": "Sector 17|Sector 35|Industrial Area|Zirakpur",
"Bhubaneswar": "Jaydev Vihar|Saheed Nagar|Nayapalli|Old Town", "Visakhapatnam": "Beach Road|Dwaraka Nagar|MVP Colony|Gajuwaka",
"Vijayawada": "Benz Circle|Governorpet|MG Road|Labbipet", "Madurai": "West Masi Street|Simmakkal|KK Nagar|Anna Nagar",
"Coimbatore": "RS Puram|Gandhipuram|Peelamedu|Saibaba Colony", "Indore": "Vijay Nagar|Palasia|Sarafa|Rajwada",
"Nagpur": "Sitabuldi|Dharampeth|Sadar|Civil Lines", "Bhopal": "MP Nagar|New Market|Arera Colony|Hamidia Road",
"Srinagar": "Dal Gate|Boulevard Road|Lal Chowk|Rajbagh", "Jammu": "Gandhi Nagar|Residency Road|Trikuta Nagar",
"Leh": "Main Bazaar|Changspa|Fort Road|Sankar", "Amritsar": "Golden Temple Road|Lawrence Road|Ranjit Avenue|Hall Bazaar",
"Dehradun": "Rajpur Road|Clock Tower|Mussoorie Road|ISBT", "Rishikesh": "Laxman Jhula|Tapovan|Ram Jhula|Muni Ki Reti",
"Haridwar": "Har Ki Pauri|Jwalapur|Bhupatwala|Railway Road", "Varanasi": "Assi Ghat|Godowlia|Cantonment|Lanka",
"Agra": "Taj Ganj|Fatehabad Road|Sadar Bazaar|Sanjay Place", "Udaipur": "Lake Pichola|Fateh Sagar|Hiran Magri|City Palace Road",
"Jodhpur": "Sardarpura|Ratanada|Clock Tower|Paota", "Jaisalmer": "Fort Road|Gandhi Chowk|Sam Road|Amar Sagar Pol",
"Mysuru": "Sayyaji Rao Road|Vijayanagar|Lakshmipuram|Chamundi Hill Road", "Shimla": "Mall Road|Lakkar Bazaar|Chhota Shimla|Sanjauli",
"Manali": "Mall Road|Old Manali|Aleo|Vashisht", "Darjeeling": "Chowrasta|Mall Road|Ghoom|Lebong",
"Gangtok": "MG Marg|Tadong|Development Area|Deorali", "Ooty": "Charing Cross|Commercial Road|Fingerpost|Coonoor Road",
"Munnar": "Munnar Town|Chithirapuram|Pallivasal|Devikulam", "Alappuzha": "Beach Road|Punnamada|Thathampally|Finishing Point",
"Puducherry": "White Town|Auroville Road|Promenade|Ariyankuppam", "Tirupati": "Tirumala|Renigunta Road|Alipiri|Leela Mahal Circle",
"Mangaluru": "Hampankatta|Kadri|Panambur|Bejai", "Kozhikode": "Mavoor Road|Beach Road|Palayam|Mananchira",
"Surat": "Adajan|Vesu|Athwa|Piplod", "Vadodara": "Alkapuri|Sayajigunj|Fatehgunj|Race Course",
}
def areas(c):
    return AREAS.get(c["name"], "City Centre|Old Town|Station Road|Main Bazaar").split("|")

def hhmm(dt): return dt.strftime("%H:%M")
def r5(x, k=5): return int(round(x / k) * k)
def pick(weighted):
    return random.choices([w[0] for w in weighted], [w[1] for w in weighted])[0]

def build_pairs(cities, dmin, dmax, factor, wf, decay):
    out, ws = [], []
    for a in cities:
        for b in cities:
            if a is b: continue
            d = hav(a, b) * factor
            if dmin <= d <= dmax:
                out.append((a, b, d)); ws.append(wf(a) * wf(b) / (1 + d / decay))
    return out, ws

# ============================================================== 1. BUSES
RTC = {
"KA": ("KSRTC Karnataka", ["Airavat Club Class (Volvo AC)", "Ambaari Dream Class (AC Sleeper)", "Rajahamsa (Semi-Luxury)", "Express"]),
"KL": ("KSRTC Kerala", ["Swift Deluxe Air Bus (AC)", "Super Fast", "Swift Deluxe", "Ordinary"]),
"AP": ("APSRTC", ["Garuda Plus (AC)", "Amaravati (Volvo AC)", "Indra (AC)", "Super Luxury", "Express"]),
"TS": ("TGSRTC", ["Lahari (AC Sleeper)", "Garuda Plus (AC)", "Rajdhani (AC)", "Super Luxury", "Express"]),
"TN": ("TNSTC / SETC", ["Ultra Deluxe", "AC Sleeper", "Deluxe", "Express"]),
"MH": ("MSRTC", ["Shivneri (Volvo AC)", "Shivshahi (AC Semi-Luxury)", "Hirkani (Semi-Luxury)", "Parivartan (Express)"]),
"GJ": ("GSRTC", ["Gurjarnagari (Express)", "Volvo AC", "Sleeper Coach", "Luxury"]),
"RJ": ("RSRTC", ["Volvo AC", "Scania AC", "Express", "Deluxe"]),
"HR": ("Haryana Roadways", ["Volvo AC", "Deluxe", "Ordinary"]),
"NL": ("NST Nagaland", ["Deluxe", "Ordinary"]),
"UP": ("UPSRTC", ["Janrath (AC)", "Volvo AC", "Scania AC", "Express"]),
"HP": ("HRTC", ["Volvo AC", "Semi Deluxe", "Deluxe", "Ordinary"]),
"PB": ("PRTC / Punbus", ["Super Luxury", "Volvo AC", "Ordinary"]),
"JK": ("JKSRTC", ["Deluxe", "Super Deluxe", "Ordinary"]),
"OD": ("OSRTC", ["Volvo AC", "Express", "Ordinary"]),
"WB": ("WBSTC / NBSTC", ["Volvo AC", "AC Deluxe", "Non-AC Express"]),
"AS": ("ASTC", ["Volvo AC", "Deluxe", "Ordinary"]),
"UK": ("Uttarakhand Roadways", ["Volvo AC", "Deluxe", "Ordinary"]),
"BR": ("BSRTC", ["AC Sleeper", "Deluxe", "Ordinary"]),
"GA": ("Kadamba Transport (KTC)", ["AC Express", "Deluxe", "Ordinary"]),
}
REG_OPS = {
"south": ["VRL Travels", "SRS Travels", "Orange Tours & Travels", "Kallada Travels", "Parveen Travels", "KPN Travels",
          "Jabbar Travels", "Kesineni Travels", "Diwakar Travels", "Morning Star Travels", "Sugama Tourist", "Greenline Travels"],
"west": ["Neeta Tours & Travels", "Paulo Travels", "Konduskar Travels", "Purple Travels", "Hans Travels", "Patel Tours & Travels", "VRL Travels"],
"north": ["Sharma Travels", "Raj National Express", "Panchal Travels", "Jain Travels", "Shree Shyam Travels", "Bhagwati Travels", "Hans Travels"],
"central": ["Shreeji Travels", "Jaiswal Travels", "Chartered Bus Service", "Raj National Express"],
"east": ["Sagar Travels", "Gupta Travels", "Mahalaxmi Travels", "Eastern Express Travels"],
"ne": ["Seven Sisters Travels", "Gupta Travels", "Eastern Express Travels"],
"isl": [],
}
PRIVATE_TYPES = [("AC Sleeper (2+1)", 30), ("Volvo B11R Multi-Axle AC Semi-Sleeper (2+2)", 18), ("AC Seater (2+2)", 14),
                 ("Non-AC Sleeper (2+1)", 14), ("Non-AC Seater (2+2)", 9), ("Scania/Mercedes Multi-Axle AC Sleeper", 10),
                 ("Bharat Benz AC Seater/Sleeper (2+1)", 5)]
def type_rate(t):
    t = t.lower()
    if "ordinary" in t: return 0.8
    if "non-ac" in t: return 1.15 if "sleeper" in t else 0.95
    if "sleeper" in t: return 1.9
    if "volvo" in t or "scania" in t or "mercedes" in t or "airavat" in t or "garuda" in t: return 1.7
    if "ac" in t: return 1.4
    return 1.05

def pick_operator(a, b, d):
    cands = []
    for s in {a["st"], b["st"]}:
        if s in RTC: cands.append((RTC[s][0], "State RTC", s, 3.0))
    regs = {a["region"], b["region"]}
    for r in regs:
        for op in REG_OPS.get(r, []): cands.append((op, "Private", None, 2.0))
    cands += [("IntrCity SmartBus", "Aggregator fleet", None, 3.0), ("FlixBus", "Aggregator fleet", None, 1.5)]
    if "north" in regs: cands.append(("Zingbus", "Aggregator fleet", None, 3.0))
    if regs <= {"south", "west"}: cands.append(("Freshbus", "Aggregator fleet", None, 3.5))
    o = random.choices(cands, [c[3] for c in cands])[0]
    return o[:3]

def bus_platforms(op, kind):
    if op == "Freshbus": return ["Freshbus App", "redBus", "AbhiBus"]
    if op == "Zingbus": return ["Zingbus App", "redBus", "Paytm Travel"]
    if op == "IntrCity SmartBus": return ["IntrCity", "redBus", "MakeMyTrip"]
    if op == "FlixBus": return ["FlixBus", "redBus"]
    if kind == "State RTC": return ["Official RTC Portal", "redBus", "AbhiBus"]
    return ["redBus"] + random.sample(["AbhiBus", "MakeMyTrip", "Paytm Travel", "Goibibo"], random.randint(1, 3))

def gen_buses():
    cities = [c for c in CITIES if c["region"] != "isl"]
    pairs, ws = build_pairs(cities, 120, 1500, 1.25, lambda c: c["w"], 350)
    rows = []
    for i in range(1, N + 1):
        a, b, d = random.choices(pairs, ws)[0]
        hill = "H" in a["tags"] or "H" in b["tags"]
        d_road = round(d * (1.35 if hill else 1.0))
        while d_road > 1600:
            a, b, d = random.choices(pairs, ws)[0]
            hill = "H" in a["tags"] or "H" in b["tags"]
            d_road = round(d * (1.35 if hill else 1.0))
        op, kind, rtc_state = pick_operator(a, b, d_road)
        btype = random.choice(RTC[rtc_state][1]) if kind == "State RTC" else pick(PRIVATE_TYPES)
        tdate = rand_date()
        speed = 52 if d_road > 400 else 45
        if hill: speed *= 0.6
        if "Leh" in (a["name"], b["name"]): speed *= 0.75
        hours = d_road / speed + 0.5
        if d_road >= 350:
            hr = pick([(17, 6), (18, 10), (19, 12), (20, 12), (21, 12), (22, 10), (23, 6), (6, 4), (7, 3), (9, 2), (14, 2)])
        else:
            hr = random.randint(5, 20)
        dep = datetime.combine(tdate, datetime.min.time()) + timedelta(hours=hr, minutes=random.choice(range(0, 60, 5)))
        arr = dep + timedelta(minutes=r5(hours * 60))
        fare = d_road * type_rate(btype) * random.uniform(0.85, 1.2)
        if tdate.weekday() >= 4: fare *= 1.1
        if hill: fare *= 1.2
        if op == "Freshbus": fare *= 0.92
        fare = max(120, r5(fare))
        sleeper = "sleeper" in btype.lower()
        bl = btype.lower()
        ac = ("non-ac" not in bl) and any(k in bl for k in ("ac", "volvo", "scania", "mercedes", "airavat", "garuda", "indra",
                                                            "shivneri", "shivshahi", "ambaari", "lahari", "janrath", "amaravati", "air bus"))
        total = random.choice([30, 32, 36, 40]) if sleeper else random.choice([40, 41, 45, 49, 52])
        am = ["Live Tracking", "Emergency Exit"]
        if ac or random.random() < 0.6: am.append("Charging Point")
        if ac: am += random.sample(["Free Wi-Fi", "Water Bottle", "Reading Light", "Snacks"], random.randint(1, 3))
        if sleeper and ac: am.append("Blanket & Pillow")
        am = sorted(set(am))
        base_rating = {"Aggregator fleet": 4.2, "State RTC": 3.8, "Private": 4.0}[kind]
        ba, bb = random.choice(areas(a)), random.choice(areas(b))
        rows.append(dict(
            bus_id=f"BUS{i:05d}", operator=op, operator_type=kind, bus_type=btype,
            is_ac=bool(ac), is_sleeper=sleeper,
            source_city=a["name"], source_state=a["state"], boarding_point=ba,
            destination_city=b["name"], destination_state=b["state"], dropping_point=bb,
            travel_date=tdate.isoformat(), departure_time=hhmm(dep), arrival_date=arr.date().isoformat(),
            arrival_time=hhmm(arr), duration_hours=round((arr - dep).total_seconds() / 3600, 2),
            distance_km=d_road, fare_inr=fare, total_seats=total,
            seats_available=random.randint(2, int(total * 0.85)),
            rating=round(min(4.9, max(2.9, random.gauss(base_rating, 0.3))), 1),
            rating_count=int(random.lognormvariate(6.2, 1.1)) + 15,
            amenities=am, booking_platforms=bus_platforms(op, kind),
            cancellation_policy=random.choice(["Free cancellation up to 24 hrs before departure",
                "Free cancellation up to 12 hrs before departure", "50% refund up to 6 hrs before departure",
                "Non-refundable within 4 hrs of departure"]),
            operating_days="Daily" if random.random() < 0.8 else random.choice(["Mon,Wed,Fri,Sun", "Tue,Thu,Sat", "Fri,Sat,Sun"]),
        ))
    return rows

# ============================================================== 2. TRAINS
# (number, name, type, src code, dst code, departure, duration hours)
CURATED_TRAINS = [
("12951","Mumbai Rajdhani Express","Rajdhani","BCT","NDLS","16:35",15.6),("12301","Howrah Rajdhani Express","Rajdhani","HWH","NDLS","16:55",17.2),
("12313","Sealdah Rajdhani Express","Rajdhani","SDAH","NDLS","16:20",17.0),("22691","Bengaluru Rajdhani Express","Rajdhani","SBC","NZM","20:50",34.0),
("12433","Chennai Rajdhani Express","Rajdhani","MAS","NZM","06:10",28.0),("12437","Secunderabad Rajdhani Express","Rajdhani","SC","NZM","06:00",25.0),
("12431","Thiruvananthapuram Rajdhani Express","Rajdhani","TVC","NZM","19:15",42.0),("12423","Dibrugarh Rajdhani Express","Rajdhani","DBRG","NDLS","20:20",37.5),
("12957","Swarna Jayanti Rajdhani Express","Rajdhani","ADI","NDLS","19:30",17.3),
("12009","Shatabdi Express","Shatabdi","BCT","ADI","06:25",7.1),("12002","Bhopal Shatabdi Express","Shatabdi","NDLS","BPL","06:00",8.5),
("12031","Amritsar Swarna Shatabdi","Shatabdi","NDLS","ASR","07:20",5.9),("12004","Lucknow Swarna Shatabdi","Shatabdi","NDLS","LKO","06:10",6.4),
("12015","Ajmer Shatabdi Express","Shatabdi","NDLS","AII","06:05",7.9),("12019","Howrah Ranchi Shatabdi","Shatabdi","HWH","RNC","06:05",7.8),
("12007","Mysuru Shatabdi Express","Shatabdi","MAS","MYS","06:00",7.0),
("12627","Karnataka Express","Superfast","SBC","NDLS","19:20",39.0),("12621","Tamil Nadu Express","Superfast","MAS","NDLS","22:00",33.0),
("12723","Telangana Express","Superfast","SC","NDLS","06:25",25.5),("12841","Coromandel Express","Superfast","HWH","MAS","14:50",26.5),
("12839","Howrah Chennai Mail","Mail","HWH","MAS","23:45",28.0),("12625","Kerala Express","Superfast","TVC","NDLS","11:15",51.0),
("12615","Grand Trunk Express","Superfast","MAS","NDLS","16:10",34.5),("12903","Golden Temple Mail","Mail","BCT","ASR","21:25",32.5),
("12295","Sanghamitra Express","Superfast","SBC","PNBE","09:00",45.0),("10103","Mandovi Express","Express","CSMT","MAO","07:10",12.5),
("12051","Jan Shatabdi Express","Jan Shatabdi","CSMT","MAO","05:25",9.2),("22119","Tejas Express","Tejas","CSMT","MAO","05:50",8.7),
("20607","Chennai Mysuru Vande Bharat Express","Vande Bharat","MAS","MYS","05:50",6.5),("22435","Vande Bharat Express","Vande Bharat","NDLS","BSB","06:00",8.0),
("12559","Shiv Ganga Express","Superfast","NDLS","BSB","18:55",13.5),("12603","Hyderabad Chennai Express","Superfast","HYB","MAS","16:55",13.5),
("12760","Charminar Express","Superfast","HYB","MAS","18:30",14.5),("12607","Lalbagh Express","Superfast","MAS","SBC","15:30",6.2),
("12639","Brindavan Express","Superfast","MAS","SBC","07:50",5.4),("12675","Kovai Express","Superfast","MAS","CBE","06:15",6.7),
("12695","Chennai Thiruvananthapuram Express","Superfast","MAS","TVC","15:30",16.3),("12617","Mangala Lakshadweep Express","Superfast","ERS","NZM","10:30",49.0),
("16345","Netravati Express","Express","LTT","TVC","11:40",26.5),("12259","Sealdah Bikaner Duronto Express","Duronto","SDAH","BKN","20:00",31.0),
("12263","Pune Nizamuddin Duronto Express","Duronto","PUNE","NZM","11:30",22.0),("12213","Yesvantpur Duronto Express","Duronto","YPR","NZM","17:30",34.0),
("12059","Kota Jan Shatabdi","Jan Shatabdi","NZM","KOTA","16:20",5.6),("12955","Mumbai Jaipur Superfast Express","Superfast","BCT","JP","18:35",18.0),
("12461","Mandore Express","Superfast","JU","NDLS","19:30",11.5),("12413","Pooja Superfast Express","Superfast","JP","JAT","18:05",14.5),
("12465","Ranthambore Express","Superfast","JP","INDB","21:05",11.5),("11021","Tirunelveli Dadar Express","Express","LTT","MDU","12:40",31.5),
]
TRAIN_SPECS = {   # speed, per-km fare by class, min fare by class, pantry, weight
"Rajdhani": (75, {"3A": 2.4, "2A": 3.4, "1A": 5.6}, True, 4),
"Shatabdi": (70, {"CC": 2.1, "EC": 4.2}, True, 6),
"Vande Bharat": (78, {"CC": 2.3, "EC": 4.3}, True, 7),
"Tejas": (70, {"CC": 2.4, "EC": 4.5}, True, 0),
"Duronto": (65, {"SL": 0.9, "3A": 2.1, "2A": 2.9, "1A": 4.9}, True, 6),
"Garib Rath": (58, {"3A": 0.95}, False, 3),
"Humsafar": (60, {"3A": 1.8}, True, 3),
"Superfast": (55, {"2S": 0.38, "SL": 0.62, "3A": 1.45, "2A": 2.1, "1A": 3.5}, None, 28),
"Express": (47, {"2S": 0.30, "SL": 0.50, "3A": 1.2, "2A": 1.75, "1A": 3.0}, None, 22),
"Mail": (46, {"2S": 0.30, "SL": 0.50, "3A": 1.2, "2A": 1.75, "1A": 3.0}, None, 8),
"Intercity": (48, {"2S": 0.35, "CC": 1.4, "SL": 0.5}, False, 12),
"Jan Shatabdi": (55, {"2S": 0.45, "CC": 1.2}, False, 3),
}
MIN_FARE = {"2S": 40, "SL": 135, "3A": 495, "2A": 705, "1A": 1185, "CC": 395, "EC": 790}
CLASS_NAMES = {"1A": "First AC", "2A": "AC 2-Tier", "3A": "AC 3-Tier", "SL": "Sleeper", "2S": "Second Sitting",
               "CC": "AC Chair Car", "EC": "Executive Chair Car"}
DAY_PATTERNS = [("Daily", 55), ("Mon,Wed,Fri", 8), ("Tue,Thu,Sat", 8), ("Sun,Tue,Thu", 5), ("Mon,Thu", 4),
                ("Wed,Sat", 4), ("Fri", 4), ("Sun", 4), ("Tue,Fri", 4), ("Mon,Wed,Fri,Sun", 4)]

def train_row(i, num, name, ttype, a_code, b_code, dep_s, dur_h):
    ca, sa = STN[a_code]; cb, sb = STN[b_code]
    d = round(hav(ca, cb) * 1.13)
    spd, rates, pantry, _ = TRAIN_SPECS[ttype]
    fares = {}
    for cl, rate in rates.items():
        fares[cl] = max(MIN_FARE[cl], r5(d * rate * random.uniform(0.96, 1.06)))
    h, m = map(int, dep_s.split(":"))
    dep = datetime(2000, 1, 1, h, m)
    arr = dep + timedelta(minutes=r5(dur_h * 60))
    day_off = (arr.date() - dep.date()).days
    if pantry is None: pantry = d > 700 and random.random() < 0.75
    halts = max(1, int(d / {"Rajdhani": 450, "Duronto": 500, "Vande Bharat": 250, "Shatabdi": 200, "Garib Rath": 220,
                             "Humsafar": 250, "Superfast": 130, "Mail": 85, "Express": 85, "Intercity": 60,
                             "Jan Shatabdi": 70, "Tejas": 250}[ttype]))
    row = dict(
        train_number=num, train_name=name, train_type=ttype,
        source_city=ca["name"], source_state=ca["state"], source_station_code=a_code, source_station=sa,
        destination_city=cb["name"], destination_state=cb["state"], destination_station_code=b_code, destination_station=sb,
        departure_time=hhmm(dep), arrival_time=hhmm(arr), arrival_day_offset=day_off,
        duration_hours=round((arr - dep).total_seconds() / 3600, 2), distance_km=d,
        avg_speed_kmph=round(d / ((arr - dep).total_seconds() / 3600)), halts=halts,
        days_of_run=pick(DAY_PATTERNS), classes_available=list(rates.keys()),
        class_names=[CLASS_NAMES[c] for c in rates],
        fare_1A_inr=fares.get("1A"), fare_2A_inr=fares.get("2A"), fare_3A_inr=fares.get("3A"),
        fare_SL_inr=fares.get("SL"), fare_2S_inr=fares.get("2S"), fare_CC_inr=fares.get("CC"), fare_EC_inr=fares.get("EC"),
        starting_fare_inr=min(fares.values()), pantry_car=bool(pantry),
        tatkal_available=ttype not in ("Garib Rath",),
        punctuality_pct=random.randint(58, 94), avg_delay_min=random.randint(4, 110),
        rating=round(min(4.8, max(3.0, random.gauss(3.9 if ttype in ("Rajdhani", "Vande Bharat", "Shatabdi", "Tejas") and False else 3.8, 0.35))), 1),
        booking_platforms=["IRCTC"] + random.sample(["ConfirmTkt", "ixigo Trains", "MakeMyTrip", "Paytm", "RailYatri", "redRail"], 3),
    )
    return row

def gen_trains():
    rows, used_num, used_name = [], set(), set()
    for k, t in enumerate(CURATED_TRAINS, 1):
        rows.append(train_row(k, *t)); used_num.add(t[0]); used_name.add(t[1])
    rail_cities = [c for c in CITIES if c["rail"]]
    pairs, ws = build_pairs(rail_cities, 100, 2700, 1.13, lambda c: c["w"], 800)
    types = [(t, s[3]) for t, s in TRAIN_SPECS.items() if s[3] > 0]
    suffix = {"Superfast": "Superfast Express", "Express": "Express", "Mail": "Mail", "Intercity": "Intercity Express",
              "Duronto": "Duronto Express", "Garib Rath": "Garib Rath Express", "Humsafar": "Humsafar Express",
              "Vande Bharat": "Vande Bharat Express", "Shatabdi": "Shatabdi Express", "Rajdhani": "Rajdhani Express",
              "Jan Shatabdi": "Jan Shatabdi Express"}
    ranges = {"Rajdhani": [(12400, 12460), (22690, 22699)], "Shatabdi": [(12000, 12060)], "Vande Bharat": [(20600, 20720), (22400, 22480)],
              "Duronto": [(12200, 12300), (22200, 22230)], "Garib Rath": [(12200, 12299), (22900, 22930)],
              "Humsafar": [(22300, 22350), (20900, 20950)], "Superfast": [(12100, 12999), (22400, 22999), (20100, 20599)],
              "Express": [(11000, 11999), (16000, 16999), (17000, 17999), (18000, 18999), (19000, 19999)],
              "Mail": [(12100, 12999), (13000, 13999)], "Intercity": [(11000, 11099), (12700, 12799), (51000, 51999)],
              "Jan Shatabdi": [(12050, 12099), (12060, 12099)]}
    guard = 0
    while len(rows) < N and guard < 100000:
        guard += 1
        a, b, d = random.choices(pairs, ws)[0]
        t = pick(types)
        metro_d = {"Delhi"}
        if t == "Rajdhani" and not (("Delhi" in (a["name"], b["name"])) and d >= 900): continue
        if t == "Shatabdi" and not (d <= 800 and (a["w"] + b["w"] >= 5)): continue
        if t == "Jan Shatabdi" and d > 600: continue
        if t == "Vande Bharat" and d > 1000: continue
        if t == "Intercity" and d > 450: continue
        if t == "Duronto" and d < 700: continue
        if t in ("Garib Rath", "Humsafar") and d < 500: continue
        if t in ("Mail", "Express", "Superfast") and d < 150: continue
        if t == "Rajdhani":
            other = b if a["name"] == "Delhi" else a
            name = f"{other['name']} Rajdhani Express"
        elif t in ("Shatabdi", "Vande Bharat"):
            name = f"{a['name']} - {b['name']} {suffix[t]}"
        else:
            name = f"{a['name']} - {b['name']} {suffix[t]}"
        if name in used_name: continue
        lo, hi = random.choice(ranges[t])
        num = str(random.randint(lo, hi))
        if num in used_num: continue
        used_num.add(num); used_name.add(name)
        spd = TRAIN_SPECS[t][0] * random.uniform(0.92, 1.08)
        dur = d / spd + 0.15 * (d / 400)
        if t in ("Shatabdi", "Vande Bharat", "Jan Shatabdi", "Tejas"):
            hr = random.choice([5, 6, 6, 7, 14, 15, 16])
        elif t == "Rajdhani": hr = random.choice([16, 17, 19, 20, 6])
        else: hr = random.randint(0, 23)
        dep_s = f"{hr:02d}:{random.choice(range(0,60,5)):02d}"
        a_code = a["rail"]; b_code = b["rail"]
        if a["name"] == "Delhi" and random.random() < 0.4: a_code = "NZM"
        if b["name"] == "Delhi" and random.random() < 0.4: b_code = "NZM"
        if a["name"] == "Mumbai": a_code = random.choice(["CSMT", "BCT", "LTT"])
        if b["name"] == "Mumbai": b_code = random.choice(["CSMT", "BCT", "LTT"])
        if a["name"] == "Bengaluru" and random.random() < 0.3: a_code = "YPR"
        if b["name"] == "Bengaluru" and random.random() < 0.3: b_code = "YPR"
        if a["name"] == "Kolkata" and random.random() < 0.3: a_code = "SDAH"
        if b["name"] == "Kolkata" and random.random() < 0.3: b_code = "SDAH"
        if a["name"] == "Hyderabad" and random.random() < 0.3: a_code = "HYB"
        if b["name"] == "Hyderabad" and random.random() < 0.3: b_code = "HYB"
        rows.append(train_row(len(rows) + 1, num, name, t, a_code, b_code, dep_s, dur))
    for i, r in enumerate(rows, 1):
        r["train_id"] = f"TRN{i:05d}"
    # put train_id first
    return [dict([("train_id", r["train_id"])] + [(k, v) for k, v in r.items() if k != "train_id"]) for r in rows]

# ============================================================== 3. FLIGHTS
AIRLINES = {  # code: (name, weight, flight-number range)
"6E": ("IndiGo", 52, (100, 7999)), "AI": ("Air India", 25, (400, 2999)), "IX": ("Air India Express", 9, (100, 2999)),
"QP": ("Akasa Air", 10, (1100, 1999)), "SG": ("SpiceJet", 6, (100, 999)), "9I": ("Alliance Air", 4, (600, 999)),
"S5": ("Star Air", 3, (100, 999)),
}
AKASA = {"BOM", "DEL", "BLR", "AMD", "PNQ", "HYD", "MAA", "COK", "GOI", "LKO", "GAU", "IXB", "AYJ", "VNS", "PAT", "BBI", "CCU", "IXC", "JAI", "NAG", "VTZ", "IDR", "TRV", "ATQ"}
TERMINALS = {
 "DEL": {"AI": "T3", "IX": "T1", "6E": "T2", "QP": "T1", "SG": "T1"},
 "BOM": {"AI": "T2", "IX": "T1", "6E": "T1", "QP": "T1", "SG": "T1"},
 "BLR": {"AI": "T2", "IX": "T1", "6E": "T1", "QP": "T2", "SG": "T1"},
 "HYD": {}, "MAA": {"AI": "T4", "6E": "T4", "IX": "T1"}, "CCU": {},
}
def term(code, al):
    return TERMINALS.get(code, {}).get(al, "T1")

def gen_flights():
    ap = [c for c in AIR]
    pairs, ws = build_pairs(ap, 250, 3000, 1.0, lambda c: c["w"] ** 2, 2500)
    rows = []
    for i in range(1, N + 1):
        while True:
            a, b, d = random.choices(pairs, ws)[0]
            d = round(d * 1.06)
            metro_a, metro_b = "M" in a["tags"], "M" in b["tags"]
            allowed = []
            for code, (nm, w, _) in AIRLINES.items():
                if code == "QP" and not (a["iata"] in AKASA and b["iata"] in AKASA): continue
                if code == "SG" and not (metro_a or metro_b): continue
                if code in ("9I", "S5") and not (d <= 900 and not (metro_a and metro_b)): continue
                if code == "AI" and not (metro_a or metro_b or (a["w"] + b["w"] >= 6)): continue
                allowed.append((code, w))
            code = pick(allowed)
            break
        name, _, (lo, hi) = AIRLINES[code]
        if code == "6E":
            ac = "ATR 72-600" if (d < 700 and not (metro_a and metro_b) and random.random() < 0.3) else random.choice(["Airbus A320neo", "Airbus A320neo", "Airbus A321neo"])
        elif code == "AI":
            ac = "Airbus A320neo" if d < 1300 else random.choice(["Airbus A321neo", "Boeing 787-8", "Airbus A350-900"])
            if d < 1300 and random.random() < 0.25: ac = "Airbus A321"
        elif code == "IX": ac = "Boeing 737-800"
        elif code == "QP": ac = "Boeing 737-8 MAX"
        elif code == "SG": ac = random.choice(["Boeing 737-800", "Boeing 737 MAX 8", "De Havilland Q400"] if d < 800 else ["Boeing 737-800", "Boeing 737 MAX 8"])
        elif code == "9I": ac = "ATR 72-600"
        else: ac = "Embraer E175" if random.random() < 0.6 else "ATR 72-600"
        cabin = "Economy"
        if code == "AI" and d > 800 and (metro_a and metro_b or random.random() < 0.3) and random.random() < 0.18 and ac != "Boeing 787-8" or (code == "AI" and "787" in ac and random.random() < 0.2):
            cabin = "Business"
        tdate = rand_date()
        hr = pick([(5, 6), (6, 10), (7, 9), (8, 8), (9, 7), (10, 6), (11, 6), (12, 5), (13, 5), (14, 5), (15, 5), (16, 6),
                   (17, 7), (18, 9), (19, 9), (20, 8), (21, 6), (22, 4), (23, 2)])
        dep = datetime.combine(tdate, datetime.min.time()) + timedelta(hours=hr, minutes=random.choice(range(0, 60, 5)))
        dur = r5(40 + d / (9.0 if "ATR" in ac or "Q400" in ac else 12.2) + random.randint(-5, 10))
        arr = dep + timedelta(minutes=dur)
        stops = 0 if random.random() < 0.96 else 1
        if stops: dur += 55; arr = dep + timedelta(minutes=dur)
        base = (1700 + d * 3.1) * random.uniform(0.8, 1.55)
        if code == "AI": base *= 1.1
        if code == "QP": base *= 0.94
        if code in ("9I", "S5"): base *= 1.15
        if tdate.weekday() in (4, 6): base *= 1.12
        if (tdate - TODAY).days < 7: base *= 1.35
        if cabin == "Business": base *= 2.5
        base = r5(base)
        taxes = r5(base * random.uniform(0.14, 0.24))
        free_bag = {"6E": 15, "AI": 25 if cabin == "Business" else 15, "IX": 15, "QP": 15, "SG": 15, "9I": 20, "S5": 20}[code]
        if cabin == "Business": free_bag = 25
        rows.append(dict(
            flight_id=f"FLT{i:05d}", airline=name, airline_code=code,
            flight_number=f"{code} {random.randint(lo, hi)}", aircraft=ac, cabin_class=cabin,
            source_city=a["name"], source_state=a["state"], source_airport_code=a["iata"],
            source_airport=AIRPORT_NAMES.get(a["iata"], f"{a['name']} Airport"), source_terminal=term(a["iata"], code),
            destination_city=b["name"], destination_state=b["state"], destination_airport_code=b["iata"],
            destination_airport=AIRPORT_NAMES.get(b["iata"], f"{b['name']} Airport"), destination_terminal=term(b["iata"], code),
            departure_date=tdate.isoformat(), departure_time=hhmm(dep), arrival_date=arr.date().isoformat(),
            arrival_time=hhmm(arr), duration_min=dur, stops=stops, distance_km=d,
            base_fare_inr=base, taxes_fees_inr=taxes, total_fare_inr=base + taxes,
            cabin_baggage_kg=7, checkin_baggage_kg=free_bag,
            meal_included=(code == "AI") or cabin == "Business",
            refundable=random.random() < (0.85 if code == "AI" else 0.55), seats_left=random.randint(1, 42),
            on_time_pct=random.randint(68, 93), booking_platforms=["Airline Website"] + random.sample(
                ["MakeMyTrip", "Goibibo", "Cleartrip", "ixigo", "EaseMyTrip", "Paytm Travel"], 3),
        ))
    return rows

# ============================================================== 4. HOTELS
TIERS = {  # base price, stars, brands, weight
"Luxury": (16000, 5, ["Taj", "ITC Hotels", "The Oberoi", "The Leela", "JW Marriott", "The St. Regis"], 7),
"Premium": (7800, 4, ["Radisson Blu", "Novotel", "Hyatt Regency", "Vivanta", "Hilton", "The Park", "Courtyard by Marriott",
                       "Sheraton Grand", "Crowne Plaza", "Holiday Inn", "Fairfield by Marriott"], 17),
"Mid-range": (3600, 3, ["Lemon Tree Hotel", "Fortune Inn", "Ramada by Wyndham", "Clarks Inn", "Sarovar Portico",
                         "Holiday Inn Express", "ibis", "Hampton by Hilton", "Regenta", "Ginger", "Local"], 29),
"Budget": (1500, 2, ["Treebo", "FabHotel", "OYO", "Collection O", "Capital O", "SPOT ON", "Local", "Local"], 31),
"Hostel": (700, 1, ["Zostel", "goStops", "The Hosteller", "Moustache Hostel"], 5),
"Homestay": (2300, 3, ["Local"], 5),
"Heritage": (9000, 4, ["Local"], 3),
"Resort": (7000, 4, ["Local"], 4),
}
A1 = "Sai Shree Royal Grand Kailash Gokul Sunrise Anand Maharaja Pearl Surya Ganga Lake Hill Green Blue Silver Golden Ashoka Rajdhani Mayur Kohinoor Sapphire Orchid Lotus Heritage Imperial Vaibhav Kanha Meera Shiv Vrindavan Aravali Nilgiri".split()
A2 = ["Residency", "Inn", "Palace", "Regency", "Stay", "Plaza", "Grand", "Retreat", "Comforts", "Suites", "Heights"]
AMEN = {"base": ["Free Wi-Fi", "Air Conditioning", "TV", "24x7 Front Desk", "Power Backup"],
        "mid": ["Restaurant", "Room Service", "Parking", "Lift", "Laundry", "CCTV"],
        "high": ["Swimming Pool", "Gym", "Bar", "Spa", "Airport Shuttle", "Business Center", "Concierge", "Banquet Hall"],
        "lux": ["Butler Service", "Fine Dining", "Private Cabana", "Valet Parking"],
        "resort": ["Swimming Pool", "Spa", "Bonfire", "Nature Walks", "Kids Play Area", "Yoga Deck"]}

def gen_hotels():
    rows, used = [], set()
    ws = [c["w"] * 1.0 for c in CITIES]
    i = 0
    while len(rows) < N:
        c = random.choices(CITIES, ws)[0]
        touristy = bool(c["tags"]); chain_ok = "M" in c["tags"] or c["w"] >= 3
        opts = []
        for t, (_, _, _, w) in TIERS.items():
            if t == "Luxury" and not (("M" in c["tags"]) or ("R" in c["tags"]) or ("B" in c["tags"])): continue
            if t == "Premium" and not chain_ok: continue
            if t in ("Hostel", "Homestay") and not touristy: continue
            if t == "Heritage" and "R" not in c["tags"]: continue
            if t == "Resort" and not any(x in c["tags"] for x in "BHWKD"): continue
            opts.append((t, w))
        tier = pick(opts)
        base, stars, brands, _ = TIERS[tier]
        brand = random.choice(brands)
        ar = random.choice(areas(c))
        if brand == "Local" or (not chain_ok and tier in ("Mid-range", "Budget") and random.random() < 0.5):
            brand = "Local"
            nm1, nm2 = random.choice(A1), random.choice(A2)
            if tier == "Homestay": name = f"{nm1} {random.choice(['Homestay', 'Home Stay', 'Villa'])}, {ar}"
            elif tier == "Heritage": name = f"{random.choice(['Haveli', 'Mahal', 'Rajmahal'])} {nm1} Heritage Hotel, {c['name']}"
            elif tier == "Resort": name = f"{nm1} {nm2} Resort & Spa, {ar}"
            else: name = f"Hotel {nm1} {nm2}, {ar}"
        else:
            name = f"{brand}, {ar}"
        if (name, c["name"]) in used: continue
        used.add((name, c["name"]))
        i += 1
        price = base * c["cost"] * random.uniform(0.7, 1.4)
        if "B" in c["tags"] and c["name"] == "Goa": price *= 1.2
        price = r5(price, 50 if price < 6000 else 100)
        gst = 12 if price <= 7500 else 18
        rmean = {"Luxury": 4.5, "Premium": 4.2, "Mid-range": 4.0, "Budget": 3.7, "Hostel": 4.3, "Homestay": 4.4, "Heritage": 4.4, "Resort": 4.3}[tier]
        am = list(AMEN["base"])
        if tier != "Hostel":
            am += random.sample(AMEN["mid"], random.randint(2, 5)) if tier != "Budget" else random.sample(AMEN["mid"], random.randint(0, 2))
        if tier in ("Premium", "Luxury", "Resort", "Heritage"): am += random.sample(AMEN["high"], random.randint(3, 6))
        if tier == "Luxury": am += random.sample(AMEN["lux"], 3)
        if tier == "Resort": am += random.sample(AMEN["resort"], 4)
        am = sorted(set(am))
        room_types = {"Luxury": ["Deluxe Room", "Premier Suite", "Luxury Suite"], "Premium": ["Superior Room", "Deluxe Room", "Executive Suite"],
                      "Mid-range": ["Standard Room", "Deluxe Room", "Family Room"], "Budget": ["Standard Room", "Deluxe Room"],
                      "Hostel": ["Dorm Bed (6-bed)", "Dorm Bed (10-bed)", "Private Room"], "Homestay": ["Private Room", "Family Suite"],
                      "Heritage": ["Heritage Room", "Royal Suite"], "Resort": ["Cottage", "Villa", "Deluxe Room"]}[tier]
        plats = ["MakeMyTrip", "Goibibo", "Booking.com", "Agoda", "Cleartrip"]
        if tier in ("Homestay", "Hostel", "Heritage"): plats.append("Airbnb" if tier != "Hostel" else "Hostelworld")
        chosen = random.sample(plats, random.randint(2, 4))
        if brand in ("OYO", "Collection O", "Capital O"): chosen.insert(0, "OYO App")
        elif brand in ("Treebo", "FabHotel", "Zostel", "Lemon Tree Hotel", "Ginger"): chosen.insert(0, f"{brand} Direct")
        elif brand != "Local": chosen.insert(0, "Brand Website")
        rows.append(dict(
            hotel_id=f"HTL{i:05d}", name=name, brand=brand if brand != "Local" else "Independent", category=tier, star_rating=stars,
            city=c["name"], state=c["state"], area=ar,
            latitude=round(c["lat"] + random.uniform(-0.045, 0.045), 5), longitude=round(c["lon"] + random.uniform(-0.045, 0.045), 5),
            distance_to_city_center_km=round(random.uniform(0.4, 12 if tier != "Resort" else 25), 1),
            nearest_airport_code=c["near_air"], distance_to_airport_km=c["near_air_km"] + random.randint(0, 8),
            nearest_railway_code=c["near_rail"], distance_to_railway_km=c["near_rail_km"] + random.randint(0, 5),
            price_per_night_inr=price, tax_pct=gst, total_price_per_night_inr=int(round(price * (1 + gst / 100))),
            room_types=random.sample(room_types, random.randint(1, len(room_types))),
            max_guests_per_room=random.choice([2, 2, 3, 4]) if tier != "Hostel" else 1,
            amenities=am, breakfast_included=random.random() < (0.7 if tier in ("Luxury", "Premium") else 0.4),
            free_cancellation=random.random() < 0.65, pay_at_hotel=random.random() < 0.5,
            couple_friendly=random.random() < 0.85, pet_friendly=random.random() < 0.15,
            check_in_time=random.choice(["12:00", "14:00", "14:00", "15:00"]), check_out_time=random.choice(["11:00", "11:00", "12:00"]),
            guest_rating=round(min(4.9, max(3.0, random.gauss(rmean, 0.28))), 1), review_count=int(random.lognormvariate(6.0, 1.0)) + 20,
            booking_platforms=chosen,
        ))
    return rows

# ============================================================== 5. ATTRACTIONS
# name, city, category, lat, lon, entry fee (INR, Indian adult)
LM = [
("Red Fort","Delhi","Fort",28.6562,77.2410,35),("India Gate","Delhi","Monument",28.6129,77.2295,0),("Qutub Minar","Delhi","Monument",28.5245,77.1855,40),
("Humayun's Tomb","Delhi","Monument",28.5933,77.2507,40),("Lotus Temple","Delhi","Temple",28.5535,77.2588,0),("Akshardham Temple","Delhi","Temple",28.6127,77.2773,0),
("Jama Masjid Delhi","Delhi","Mosque",28.6507,77.2334,0),("Chandni Chowk","Delhi","Market",28.6506,77.2303,0),("Lodhi Garden","Delhi","Park",28.5931,77.2197,0),
("National Museum Delhi","Delhi","Museum",28.6118,77.2192,20),("Hauz Khas Village","Delhi","Market",28.5494,77.2001,0),("Raj Ghat","Delhi","Monument",28.6406,77.2495,0),
("Taj Mahal","Agra","Monument",27.1751,78.0421,50),("Agra Fort","Agra","Fort",27.1795,78.0211,40),("Fatehpur Sikri","Agra","Monument",27.0940,77.6679,40),
("Mehtab Bagh","Agra","Park",27.1790,78.0422,30),("Itimad-ud-Daulah Tomb","Agra","Monument",27.1925,78.0306,30),
("Amber Fort","Jaipur","Fort",26.9855,75.8513,100),("Hawa Mahal","Jaipur","Palace",26.9239,75.8267,50),("City Palace Jaipur","Jaipur","Palace",26.9258,75.8237,200),
("Jantar Mantar Jaipur","Jaipur","Monument",26.9247,75.8246,50),("Nahargarh Fort","Jaipur","Fort",26.9373,75.8153,50),("Jal Mahal","Jaipur","Lake",26.9535,75.8462,0),
("Albert Hall Museum","Jaipur","Museum",26.9117,75.8195,40),
("City Palace Udaipur","Udaipur","Palace",24.5764,73.6835,300),("Lake Pichola","Udaipur","Lake",24.5726,73.6788,0),("Saheliyon Ki Bari","Udaipur","Park",24.5994,73.6894,10),
("Sajjangarh Monsoon Palace","Udaipur","Palace",24.5977,73.6557,80),("Fateh Sagar Lake","Udaipur","Lake",24.6042,73.6772,0),
("Mehrangarh Fort","Jodhpur","Fort",26.2979,73.0184,200),("Umaid Bhawan Palace","Jodhpur","Palace",26.2652,73.0475,30),("Jaswant Thada","Jodhpur","Monument",26.3012,73.0209,30),
("Clock Tower & Sardar Market","Jodhpur","Market",26.2954,73.0222,0),
("Jaisalmer Fort","Jaisalmer","Fort",26.9124,70.9127,0),("Sam Sand Dunes","Jaisalmer","Desert",26.8350,70.5200,0),("Gadisar Lake","Jaisalmer","Lake",26.9071,70.9150,0),
("Patwon Ki Haveli","Jaisalmer","Heritage Site",26.9137,70.9136,50),("Junagarh Fort","Bikaner","Fort",28.0178,73.3118,50),
("Brahma Temple Pushkar","Pushkar","Temple",26.4887,74.5546,0),("Pushkar Lake","Pushkar","Lake",26.4902,74.5521,0),
("Dilwara Jain Temples","Mount Abu","Temple",24.6018,72.7197,0),("Nakki Lake","Mount Abu","Lake",24.5926,72.7156,0),("Ajmer Sharif Dargah","Ajmer","Mosque",26.4565,74.6283,0),
("Ranthambore National Park","Ranthambore","Wildlife",26.0173,76.5026,1000),
("Gateway of India","Mumbai","Monument",18.9220,72.8347,0),("Marine Drive","Mumbai","Viewpoint",18.9437,72.8231,0),("Chhatrapati Shivaji Maharaj Terminus","Mumbai","Heritage Site",18.9398,72.8355,0),
("Elephanta Caves","Mumbai","Cave",18.9633,72.9315,40),("Siddhivinayak Temple","Mumbai","Temple",19.0169,72.8302,0),("Haji Ali Dargah","Mumbai","Mosque",18.9827,72.8089,0),
("Juhu Beach","Mumbai","Beach",19.0948,72.8265,0),("Sanjay Gandhi National Park","Mumbai","Wildlife",19.2147,72.9106,77),("Chhatrapati Shivaji Maharaj Vastu Sangrahalaya","Mumbai","Museum",18.9269,72.8326,100),
("Shaniwar Wada","Pune","Fort",18.5195,73.8553,25),("Aga Khan Palace","Pune","Palace",18.5524,73.9016,25),("Sinhagad Fort","Pune","Fort",18.3663,73.7559,0),
("Ajanta Caves","Aurangabad","Cave",20.5519,75.7033,40),("Ellora Caves","Aurangabad","Cave",20.0268,75.1790,40),("Bibi Ka Maqbara","Aurangabad","Monument",19.9019,75.3205,25),
("Daulatabad Fort","Aurangabad","Fort",19.9429,75.2133,25),("Trimbakeshwar Temple","Nashik","Temple",19.9322,73.5309,0),("Sula Vineyards","Nashik","Winery",20.0100,73.6880,0),
("Sai Baba Temple Shirdi","Shirdi","Temple",19.7667,74.4772,0),("Karla Caves","Lonavala","Cave",18.7835,73.4707,25),("Bhushi Dam","Lonavala","Viewpoint",18.7330,73.4040,0),
("Basilica of Bom Jesus","Goa","Church",15.5009,73.9116,0),("Fort Aguada","Goa","Fort",15.4925,73.7737,0),("Baga Beach","Goa","Beach",15.5553,73.7517,0),
("Calangute Beach","Goa","Beach",15.5440,73.7550,0),("Palolem Beach","Goa","Beach",15.0100,74.0230,0),("Anjuna Flea Market","Goa","Market",15.5736,73.7413,0),
("Dudhsagar Falls","Goa","Waterfall",15.3144,74.3143,0),("Chapora Fort","Goa","Fort",15.6055,73.7360,0),("Fontainhas Latin Quarter","Goa","Heritage Site",15.4985,73.8330,0),
("Lalbagh Botanical Garden","Bengaluru","Park",12.9507,77.5848,30),("Bangalore Palace","Bengaluru","Palace",12.9988,77.5921,270),("Cubbon Park","Bengaluru","Park",12.9763,77.5929,0),
("ISKCON Temple Bangalore","Bengaluru","Temple",13.0098,77.5511,0),("Vidhana Soudha","Bengaluru","Monument",12.9796,77.5906,0),("Bannerghatta National Park","Bengaluru","Wildlife",12.8000,77.5770,90),
("Mysore Palace","Mysuru","Palace",12.3052,76.6552,100),("Chamundi Hills","Mysuru","Temple",12.2724,76.6700,0),("Brindavan Gardens","Mysuru","Park",12.4217,76.5722,50),
("Mysore Zoo","Mysuru","Zoo",12.3015,76.6520,100),
("Virupaksha Temple","Hampi","Temple",15.3350,76.4600,0),("Vittala Temple","Hampi","Temple",15.3412,76.4757,40),("Lotus Mahal","Hampi","Monument",15.3306,76.4672,40),
("Matanga Hill","Hampi","Viewpoint",15.3334,76.4693,0),
("Abbey Falls","Madikeri","Waterfall",12.4503,75.7287,15),("Raja's Seat","Madikeri","Viewpoint",12.4208,75.7391,15),("Dubare Elephant Camp","Madikeri","Wildlife",12.3167,75.9333,0),
("Panambur Beach","Mangaluru","Beach",12.9406,74.8115,0),("Kadri Manjunath Temple","Mangaluru","Temple",12.8880,74.8470,0),
("Charminar","Hyderabad","Monument",17.3616,78.4747,25),("Golconda Fort","Hyderabad","Fort",17.3833,78.4011,25),("Ramoji Film City","Hyderabad","Theme Park",17.2543,78.6808,1250),
("Hussain Sagar Lake","Hyderabad","Lake",17.4239,78.4738,0),("Salar Jung Museum","Hyderabad","Museum",17.3713,78.4804,20),("Chowmahalla Palace","Hyderabad","Palace",17.3578,78.4717,80),
("Birla Mandir Hyderabad","Hyderabad","Temple",17.4062,78.4691,0),
("Marina Beach","Chennai","Beach",13.0500,80.2824,0),("Kapaleeshwarar Temple","Chennai","Temple",13.0337,80.2697,0),("Fort St. George","Chennai","Fort",13.0796,80.2870,25),
("Government Museum Chennai","Chennai","Museum",13.0715,80.2569,15),("Santhome Cathedral","Chennai","Church",13.0334,80.2785,0),
("Shore Temple","Mahabalipuram","Temple",12.6168,80.1992,40),("Pancha Rathas","Mahabalipuram","Monument",12.6091,80.2022,40),("Arjuna's Penance","Mahabalipuram","Monument",12.6177,80.1930,0),
("Meenakshi Amman Temple","Madurai","Temple",9.9195,78.1193,0),("Thirumalai Nayak Palace","Madurai","Palace",9.9155,78.1257,50),("Gandhi Memorial Museum","Madurai","Museum",9.9340,78.1450,0),
("Ramanathaswamy Temple","Rameswaram","Temple",9.2880,79.3174,0),("Pamban Bridge","Rameswaram","Viewpoint",9.2830,79.2060,0),
("Vivekananda Rock Memorial","Kanyakumari","Monument",8.0780,77.5550,50),("Kumari Amman Temple","Kanyakumari","Temple",8.0783,77.5512,0),
("Brihadisvara Temple","Thanjavur","Temple",10.7828,79.1318,0),("Rockfort Temple","Tiruchirappalli","Temple",10.8284,78.6975,15),("Srirangam Ranganathaswamy Temple","Tiruchirappalli","Temple",10.8626,78.6914,0),
("Ooty Botanical Garden","Ooty","Park",11.4195,76.7110,30),("Doddabetta Peak","Ooty","Viewpoint",11.4010,76.7350,10),("Ooty Lake","Ooty","Lake",11.4064,76.6850,15),
("Kodaikanal Lake","Kodaikanal","Lake",10.2352,77.4890,0),("Coaker's Walk","Kodaikanal","Viewpoint",10.2310,77.4880,15),("Pillar Rocks","Kodaikanal","Viewpoint",10.2070,77.4690,10),
("Isha Yoga Center & Adiyogi","Coimbatore","Temple",10.9726,76.7385,0),("Marudhamalai Temple","Coimbatore","Temple",11.0467,76.8567,0),
("Promenade Beach","Puducherry","Beach",11.9340,79.8330,0),("Auroville Matrimandir","Puducherry","Spiritual Site",12.0069,79.8103,0),("Paradise Beach","Puducherry","Beach",11.8960,79.8120,50),
("Sri Aurobindo Ashram","Puducherry","Spiritual Site",11.9360,79.8350,0),
("Chinese Fishing Nets Fort Kochi","Kochi","Heritage Site",9.9658,76.2420,0),("Mattancherry Palace","Kochi","Palace",9.9577,76.2594,5),("Paradesi Synagogue & Jew Town","Kochi","Heritage Site",9.9570,76.2590,5),
("Marine Drive Kochi","Kochi","Viewpoint",9.9780,76.2760,0),
("Alleppey Backwaters","Alappuzha","Backwaters",9.4981,76.3388,0),("Marari Beach","Alappuzha","Beach",9.6010,76.3000,0),("Alappuzha Beach","Alappuzha","Beach",9.4980,76.3220,0),
("Eravikulam National Park","Munnar","Wildlife",10.1950,77.0600,200),("Mattupetty Dam","Munnar","Lake",10.1062,77.1220,15),("Tea Museum Munnar","Munnar","Museum",10.0889,77.0595,125),
("Top Station","Munnar","Viewpoint",10.1500,77.2400,0),
("Padmanabhaswamy Temple","Thiruvananthapuram","Temple",8.4828,76.9436,0),("Kovalam Beach","Thiruvananthapuram","Beach",8.4004,76.9787,0),("Napier Museum","Thiruvananthapuram","Museum",8.5088,76.9528,20),
("Kozhikode Beach","Kozhikode","Beach",11.2630,75.7690,0),("Kappad Beach","Kozhikode","Beach",11.3800,75.7210,0),
("Victoria Memorial","Kolkata","Monument",22.5448,88.3426,30),("Howrah Bridge","Kolkata","Monument",22.5851,88.3468,0),("Dakshineswar Kali Temple","Kolkata","Temple",22.6552,88.3573,0),
("Indian Museum Kolkata","Kolkata","Museum",22.5580,88.3510,75),("Marble Palace","Kolkata","Palace",22.5855,88.3624,0),("College Street Book Market","Kolkata","Market",22.5744,88.3639,0),
("Belur Math","Kolkata","Spiritual Site",22.6325,88.3555,0),
("Tiger Hill","Darjeeling","Viewpoint",26.9895,88.2740,50),("Batasia Loop","Darjeeling","Viewpoint",27.0225,88.2415,50),("Darjeeling Himalayan Railway Toy Train","Darjeeling","Heritage Site",27.0420,88.2625,1200),
("Peace Pagoda Darjeeling","Darjeeling","Spiritual Site",27.0165,88.2578,0),("Himalayan Mountaineering Institute","Darjeeling","Museum",27.0521,88.2504,100),
("Tsomgo Lake","Gangtok","Lake",27.3750,88.7610,0),("Rumtek Monastery","Gangtok","Monastery",27.2925,88.5380,10),("Nathula Pass","Gangtok","Viewpoint",27.3866,88.8310,0),
("MG Marg Gangtok","Gangtok","Market",27.3314,88.6130,0),("Hanuman Tok","Gangtok","Temple",27.3467,88.6389,0),
("Elephant Falls","Shillong","Waterfall",25.5390,91.8200,20),("Umiam Lake","Shillong","Lake",25.6620,91.8860,0),("Shillong Peak","Shillong","Viewpoint",25.5370,91.8670,20),
("Don Bosco Museum","Shillong","Museum",25.5710,91.8840,200),
("Kamakhya Temple","Guwahati","Temple",26.1665,91.7058,0),("Umananda Temple","Guwahati","Temple",26.1946,91.7465,0),("Assam State Museum","Guwahati","Museum",26.1869,91.7480,10),
("Kaziranga National Park","Kaziranga","Wildlife",26.5775,93.1711,250),
("Lingaraj Temple","Bhubaneswar","Temple",20.2380,85.8338,0),("Udayagiri & Khandagiri Caves","Bhubaneswar","Cave",20.2625,85.7860,25),("Dhauli Shanti Stupa","Bhubaneswar","Spiritual Site",20.1920,85.8380,0),
("Jagannath Temple Puri","Puri","Temple",19.8049,85.8180,0),("Konark Sun Temple","Puri","Temple",19.8876,86.0945,40),("Puri Beach","Puri","Beach",19.7983,85.8250,0),
("RK Beach","Visakhapatnam","Beach",17.7140,83.3230,0),("Kailasagiri","Visakhapatnam","Park",17.7480,83.3420,10),("Borra Caves","Visakhapatnam","Cave",18.2800,82.8800,60),
("INS Kurusura Submarine Museum","Visakhapatnam","Museum",17.7143,83.3240,100),
("Kanaka Durga Temple","Vijayawada","Temple",16.5148,80.6054,0),("Prakasam Barrage","Vijayawada","Viewpoint",16.5064,80.6015,0),("Undavalli Caves","Vijayawada","Cave",16.4952,80.5806,15),
("Tirumala Venkateswara Temple","Tirupati","Temple",13.6833,79.3474,0),("Sri Padmavathi Temple Tiruchanur","Tirupati","Temple",13.6035,79.4500,0),("Kapila Theertham","Tirupati","Waterfall",13.6490,79.4140,0),
("Bara Imambara","Lucknow","Monument",26.8693,80.9120,50),("Rumi Darwaza","Lucknow","Monument",26.8690,80.9135,0),("British Residency Lucknow","Lucknow","Heritage Site",26.8710,80.9230,25),
("Chota Imambara","Lucknow","Monument",26.8727,80.9060,25),("Ambedkar Memorial Park","Lucknow","Park",26.8419,80.9899,15),
("Kashi Vishwanath Temple","Varanasi","Temple",25.3109,83.0107,0),("Dashashwamedh Ghat","Varanasi","Ghat",25.3070,83.0105,0),("Sarnath","Varanasi","Heritage Site",25.3811,83.0227,25),
("Assi Ghat","Varanasi","Ghat",25.2893,83.0063,0),("Ramnagar Fort","Varanasi","Fort",25.2689,83.0265,50),
("Triveni Sangam","Prayagraj","Spiritual Site",25.4225,81.8861,0),("Anand Bhavan","Prayagraj","Museum",25.4513,81.8465,25),
("Ram Janmabhoomi Mandir","Ayodhya","Temple",26.7956,82.1941,0),("Hanuman Garhi","Ayodhya","Temple",26.8003,82.2064,0),("Saryu Ghat","Ayodhya","Ghat",26.8014,82.2042,0),
("Har Ki Pauri","Haridwar","Ghat",29.9560,78.1690,0),("Mansa Devi Temple","Haridwar","Temple",29.9610,78.1670,0),("Chandi Devi Temple","Haridwar","Temple",29.9615,78.1900,0),
("Laxman Jhula","Rishikesh","Viewpoint",30.1269,78.3299,0),("Triveni Ghat","Rishikesh","Ghat",30.1031,78.2993,0),("Beatles Ashram","Rishikesh","Heritage Site",30.1117,78.3215,150),
("Ram Jhula","Rishikesh","Viewpoint",30.1237,78.3042,0),
("Robber's Cave","Dehradun","Cave",30.3916,78.0719,50),("Sahastradhara","Dehradun","Waterfall",30.3870,78.1330,50),("Forest Research Institute","Dehradun","Museum",30.3394,77.9967,20),
("Kempty Falls","Mussoorie","Waterfall",30.4133,78.0219,0),("Mall Road Mussoorie","Mussoorie","Market",30.4598,78.0664,0),("Gun Hill","Mussoorie","Viewpoint",30.4620,78.0650,0),
("Naini Lake","Nainital","Lake",29.3919,79.4542,0),("Snow View Point","Nainital","Viewpoint",29.4000,79.4570,250),("Naina Devi Temple","Nainital","Temple",29.3955,79.4515,0),
("The Ridge Shimla","Shimla","Viewpoint",31.1048,77.1734,0),("Jakhoo Temple","Shimla","Temple",31.1022,77.1850,0),("Kufri","Shimla","Viewpoint",31.0982,77.2672,0),
("Mall Road Shimla","Shimla","Market",31.1043,77.1717,0),
("Solang Valley","Manali","Adventure",32.3160,77.1570,0),("Rohtang Pass","Manali","Viewpoint",32.3716,77.2466,550),("Hadimba Devi Temple","Manali","Temple",32.2480,77.1800,0),
("Old Manali","Manali","Market",32.2590,77.1730,0),("Vashisht Hot Springs","Manali","Spiritual Site",32.2650,77.1890,0),
("Dalai Lama Temple Complex","Dharamshala","Monastery",32.2310,76.3220,0),("Bhagsu Waterfall","Dharamshala","Waterfall",32.2465,76.3430,0),
("Rock Garden Chandigarh","Chandigarh","Park",30.7525,76.8101,30),("Sukhna Lake","Chandigarh","Lake",30.7421,76.8188,0),("Rose Garden Chandigarh","Chandigarh","Park",30.7465,76.7790,0),
("Capitol Complex","Chandigarh","Heritage Site",30.7586,76.8050,0),
("Golden Temple","Amritsar","Temple",31.6200,74.8765,0),("Jallianwala Bagh","Amritsar","Monument",31.6205,74.8802,0),("Wagah Border","Amritsar","Viewpoint",31.6040,74.5730,0),
("Partition Museum","Amritsar","Museum",31.6213,74.8795,10),("Durgiana Temple","Amritsar","Temple",31.6330,74.8652,0),
("Raghunath Temple Jammu","Jammu","Temple",32.7300,74.8570,0),("Vaishno Devi Temple","Katra","Temple",33.0299,74.9491,0),
("Dal Lake","Srinagar","Lake",34.1100,74.8700,0),("Shalimar Bagh","Srinagar","Park",34.1445,74.8685,24),("Nishat Bagh","Srinagar","Park",34.1240,74.8760,24),
("Hazratbal Shrine","Srinagar","Mosque",34.1280,74.8420,0),
("Leh Palace","Leh","Palace",34.1659,77.5857,25),("Shanti Stupa","Leh","Spiritual Site",34.1790,77.5790,0),("Pangong Tso","Leh","Lake",33.7595,78.6674,400),
("Khardung La","Leh","Viewpoint",34.2788,77.6040,0),("Thiksey Monastery","Leh","Monastery",34.0580,77.6680,30),
("Cellular Jail","Port Blair","Museum",11.6730,92.7480,30),("Radhanagar Beach","Port Blair","Beach",11.9800,92.9450,0),("Ross Island","Port Blair","Heritage Site",11.6780,92.7640,50),
("Kangla Fort","Imphal","Fort",24.8070,93.9470,0),("Ima Keithel Market","Imphal","Market",24.8050,93.9420,0),("Ujjayanta Palace","Agartala","Palace",23.8355,91.2790,0),
("Sanchi Stupa","Bhopal","Monument",23.4793,77.7399,40),("Upper Lake Bhopal","Bhopal","Lake",23.2540,77.3820,0),("Taj-ul-Masajid","Bhopal","Mosque",23.2670,77.3900,0),
("Bhimbetka Rock Shelters","Bhopal","Heritage Site",22.9390,77.6120,40),("Rajwada Palace","Indore","Palace",22.7186,75.8553,20),("Lal Bagh Palace","Indore","Palace",22.7040,75.8470,20),
("Sarafa Bazaar","Indore","Market",22.7180,75.8560,0),("Mahakaleshwar Temple","Ujjain","Temple",23.1828,75.7682,0),
("Gwalior Fort","Gwalior","Fort",26.2300,78.1690,75),("Jai Vilas Palace","Gwalior","Palace",26.2150,78.1640,400),
("Khajuraho Western Group of Temples","Khajuraho","Temple",24.8518,79.9199,40),("Marble Rocks Bhedaghat","Jabalpur","Viewpoint",23.1305,79.7990,30),
("Mahabodhi Temple","Gaya","Temple",24.6961,84.9913,0),("Golghar","Patna","Monument",25.6190,85.1466,10),("Takht Sri Patna Sahib","Patna","Temple",25.6180,85.1990,0),
("Nalanda Mahavihara","Patna","Heritage Site",25.1366,85.4430,25),
("Sabarmati Ashram","Ahmedabad","Museum",23.0607,72.5800,0),("Adalaj Stepwell","Ahmedabad","Heritage Site",23.1670,72.5810,25),("Sidi Saiyyed Mosque","Ahmedabad","Mosque",23.0272,72.5805,0),
("Kankaria Lake","Ahmedabad","Lake",22.9998,72.6020,25),("Laxmi Vilas Palace","Vadodara","Palace",22.2970,73.1930,250),("Champaner-Pavagadh Archaeological Park","Vadodara","Heritage Site",22.4850,73.5330,40),
("Dumas Beach","Surat","Beach",21.0850,72.7140,0),("Deekshabhoomi","Nagpur","Spiritual Site",21.1280,79.0570,0),
("Tawang Monastery","Tawang","Monastery",27.5860,91.8590,30),("Kohima War Cemetery","Kohima","Monument",25.6561,94.1050,0),
("Kingdom of Dreams","Gurugram","Theme Park",28.4676,77.0724,1499),("Brahma Sarovar","Kurukshetra","Lake",29.9660,76.8300,0),
("Diu Fort","Diu","Fort",20.7109,71.0040,0),("Nagoa Beach","Diu","Beach",20.6980,70.9120,0),
]
UNESCO = {"Taj Mahal", "Agra Fort", "Fatehpur Sikri", "Qutub Minar", "Humayun's Tomb", "Red Fort", "Amber Fort", "Jantar Mantar Jaipur",
          "Jaisalmer Fort", "Mehrangarh Fort", "Ajanta Caves", "Ellora Caves", "Elephanta Caves", "Chhatrapati Shivaji Maharaj Terminus",
          "Virupaksha Temple", "Vittala Temple", "Lotus Mahal", "Konark Sun Temple", "Khajuraho Western Group of Temples", "Sanchi Stupa",
          "Bhimbetka Rock Shelters", "Brihadisvara Temple", "Shore Temple", "Pancha Rathas", "Arjuna's Penance", "Mahabodhi Temple",
          "Nalanda Mahavihara", "Champaner-Pavagadh Archaeological Park", "Darjeeling Himalayan Railway Toy Train", "Kaziranga National Park",
          "Capitol Complex", "Gwalior Fort"}
ASI_CATS = {"Fort", "Monument", "Cave", "Heritage Site", "Palace"}
HOURS = {"Fort": ("09:00", "17:30"), "Monument": ("09:00", "17:30"), "Palace": ("09:30", "17:30"), "Museum": ("10:00", "17:00"),
         "Temple": ("05:30", "21:00"), "Mosque": ("05:00", "21:00"), "Church": ("06:00", "18:30"), "Park": ("06:00", "18:30"),
         "Lake": ("00:00", "23:59"), "Beach": ("00:00", "23:59"), "Market": ("10:00", "21:00"), "Wildlife": ("06:00", "17:30"),
         "Zoo": ("09:00", "17:00"), "Waterfall": ("08:00", "18:00"), "Viewpoint": ("05:00", "19:00"), "Cave": ("09:00", "17:00"),
         "Monastery": ("06:00", "18:00"), "Ghat": ("00:00", "23:59"), "Heritage Site": ("09:00", "17:30"), "Spiritual Site": ("05:00", "20:00"),
         "Backwaters": ("06:00", "18:00"), "Desert": ("06:00", "20:00"), "Adventure": ("08:00", "17:00"), "Theme Park": ("09:00", "18:00"),
         "Winery": ("11:00", "20:00")}
DURATION = {"Fort": 2.5, "Monument": 1.5, "Palace": 2, "Museum": 2, "Temple": 1, "Mosque": 1, "Church": 1, "Park": 1.5, "Lake": 1.5,
            "Beach": 3, "Market": 2, "Wildlife": 4, "Zoo": 3, "Waterfall": 1.5, "Viewpoint": 1, "Cave": 2, "Monastery": 1.5, "Ghat": 1.5,
            "Heritage Site": 2, "Spiritual Site": 1.5, "Backwaters": 4, "Desert": 4, "Adventure": 4, "Theme Park": 7, "Winery": 2}
def best_season(c):
    t = c["tags"]
    if c["name"] == "Leh": return "May-Sep"
    if "H" in t: return "Mar-Jun, Sep-Nov"
    if "B" in t or "K" in t: return "Nov-Feb"
    if "D" in t: return "Oct-Mar"
    if "W" in t: return "Oct-Apr"
    return "Oct-Mar"

def exp_templates(c):
    t, nm = c["tags"], c["name"]
    ar = areas(c)
    out = []
    if "H" in t:
        out += [(f"Sunrise Viewpoint Drive near {nm}", "Nature & Outdoors", (600, 1800), 3, "Mar-Jun, Sep-Nov"),
                (f"Day Trek near {nm}", "Adventure", (800, 2500), 6, "Mar-Jun, Sep-Nov")]
    if "B" in t:
        out += [(f"Sunset Beach Walk & Water Sports, {nm}", "Adventure", (500, 2500), 3, "Nov-Feb")]
    if "K" in t:
        out += [(f"Backwater Boat Ride, {nm}", "Nature & Outdoors", (700, 3500), 3, "Sep-Mar")]
    if "W" in t:
        out += [(f"Jungle Safari near {nm}", "Wildlife", (1500, 3500), 3.5, "Oct-Apr")]
    if "D" in t:
        out += [(f"Camel Safari & Desert Camp, {nm}", "Adventure", (1500, 4500), 6, "Oct-Mar")]
    if "S" in t:
        out += [(f"Evening Aarti & Temple Trail, {nm}", "Spiritual", (0, 500), 2, "Oct-Mar")]
    if nm == "Rishikesh":
        out += [("White-Water Rafting, Shivpuri to Rishikesh", "Adventure", (1000, 2500), 3, "Sep-Jun"),
                ("Bungee Jumping & Giant Swing, Mohan Chatti", "Adventure", (3500, 4500), 2, "Oct-Jun")]
    out += [(f"{ar[0]} Heritage Walk", "Walking Tour", (300, 900), 2.5, "Oct-Mar"),
            (f"{ar[min(1, len(ar)-1)]} Street Food Trail", "Food & Drink", (500, 1600), 3, "Oct-Mar"),
            (f"Local Market Shopping, {ar[min(2, len(ar)-1)]}", "Shopping", (0, 0), 2, "Oct-Mar"),
            (f"{nm} Full-Day City Sightseeing Tour", "Guided Tour", (800, 2800), 8, "Oct-Mar"),
            (f"Traditional Cooking Class in {nm}", "Food & Drink", (1200, 3200), 3, "Oct-Mar"),
            (f"Cultural Dance & Music Evening, {nm}", "Culture", (400, 1600), 1.5, "Oct-Mar")]
    return out

def gen_attractions():
    rows = []
    def common(i, name, rtype, cat, c, lat, lon, fee, fee_f, op, cl, closed, dur, season, rating, rev, unesco, tags, desc):
        crowd = random.choices(["Low", "Moderate", "High", "Very High"], [2, 4, 3, 1] if not unesco else [0, 2, 5, 3])[0]
        return dict(
            attraction_id=f"ATR{i:05d}", name=name, record_type=rtype, category=cat, city=c["name"], state=c["state"],
            latitude=lat, longitude=lon, entry_fee_inr_indian=fee, entry_fee_inr_foreigner=fee_f, opening_time=op, closing_time=cl,
            closed_on=closed, avg_visit_duration_hours=dur, best_season=season, rating=rating, review_count=rev,
            crowd_level=crowd, unesco_world_heritage=unesco, family_friendly=random.random() < 0.9,
            wheelchair_accessible=random.random() < (0.35 if cat in ("Fort", "Cave", "Waterfall", "Viewpoint", "Adventure") else 0.6),
            photography_allowed=not (cat in ("Temple", "Spiritual Site", "Monastery") and random.random() < 0.35),
            nearest_airport_code=c["near_air"], distance_to_airport_km=c["near_air_km"] + random.randint(0, 10),
            nearest_railway_code=c["near_rail"], distance_to_railway_km=c["near_rail_km"] + random.randint(0, 6),
            tags=tags, description=desc)
    for name, cn, cat, lat, lon, fee in LM:
        c = CITY[cn]
        i = len(rows) + 1
        un = name in UNESCO
        if name == "Taj Mahal": ff = 1100
        elif fee == 0: ff = 0
        elif cat in ASI_CATS: ff = fee * (12 if un or fee <= 50 else 3)
        else: ff = fee * 3
        op, cl = HOURS.get(cat, ("09:00", "17:30"))
        closed = {"Taj Mahal": "Friday", "Ajanta Caves": "Monday", "Ellora Caves": "Tuesday", "Red Fort": "Monday"}.get(name)
        if not closed:
            closed = "Monday" if cat == "Museum" else ("Friday" if name == "Salar Jung Museum" else "Open all days")
        tags = [cat.lower().replace(" ", "-"), c["region"]] + (["unesco"] if un else []) + [k for k, v in
                {"H": "hill-station", "B": "beach-destination", "D": "desert", "S": "pilgrimage", "R": "heritage", "W": "wildlife", "K": "backwaters"}.items() if k in c["tags"]]
        fee_txt = "free entry" if fee == 0 else f"entry from INR {fee}"
        desc = f"{name} is a well-known {cat.lower()} in {c['name']}, {c['state']} ({fee_txt}); a regular on India travel itineraries."
        rows.append(common(i, name, "Landmark", cat, c, lat, lon, fee, ff, op, cl, closed, DURATION.get(cat, 2),
                           best_season(c), round(random.uniform(4.1, 4.8), 1), int(random.lognormvariate(9.3, 1.0)) + 800, un, tags, desc))
    # experiences, round-robin across cities (most touristy first)
    ordered = sorted(CITIES, key=lambda c: -c["w"])
    tmpl = {c["name"]: exp_templates(c) for c in ordered}
    rnd = 0
    while len(rows) < N and rnd < 12:
        for c in ordered:
            if len(rows) >= N: break
            if rnd >= len(tmpl[c["name"]]): continue
            name, cat, (flo, fhi), dur, season = tmpl[c["name"]][rnd]
            fee = 0 if fhi == 0 else r5(random.uniform(flo, fhi), 50)
            op, cl = ("06:00", "19:00") if cat in ("Adventure", "Nature & Outdoors", "Wildlife") else (("17:00", "21:00") if cat in ("Culture",) else ("09:00", "20:00"))
            lat = round(c["lat"] + random.uniform(-0.03, 0.03), 5); lon = round(c["lon"] + random.uniform(-0.03, 0.03), 5)
            tags = [cat.lower().replace(" & ", "-").replace(" ", "-"), "experience", c["region"]]
            desc = f"{name}: a popular guided/self-paced activity in {c['name']}, {c['state']}; typically {dur} hours."
            rows.append(common(len(rows) + 1, name, "Experience", cat, c, lat, lon, fee, fee, op, cl, "Open all days", dur, season,
                               round(random.uniform(3.9, 4.8), 1), int(random.lognormvariate(6.2, 1.0)) + 25, False, tags, desc))
        rnd += 1
    return rows[:N]

# ============================================================== writers
def write(name, rows):
    assert len(rows) == N, (name, len(rows))
    keys = list(rows[0].keys())
    with open(f"{JSON_DIR}/{name}.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    with open(f"{CSV_DIR}/{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("|".join(map(str, v)) if isinstance(v, list) else ("" if v is None else v)) for k, v in r.items()})
    print(f"{name}: {len(rows)} records, {len(keys)} fields")

if __name__ == "__main__":
    write("buses", gen_buses())
    write("trains", gen_trains())
    write("flights", gen_flights())
    write("hotels", gen_hotels())
    write("attractions", gen_attractions())
