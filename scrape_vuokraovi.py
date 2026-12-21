import requests
from bs4 import BeautifulSoup
from datetime import date
import gspread
from google.oauth2.service_account import Credentials
import json
import os
import re
import sys
import time

# --- CONFIG ---
SHEET_NAME = "Vuokraovi_Github"  # Change to your Google Sheet name
CREDS_FILE = "credentials.json"  # Google service account credentials

URLS = [
    # Helsinki, Espoo, Vantaa (original 48)
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2369410862",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2369410781",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2369410692",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2369410550",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2369409887",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2369409516",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2369410032",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2369410232",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2369411385",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2369411482",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2369411562",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2369411676",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2380408729",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2380487133",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2380487724",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2380487902",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2380488061",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2380488134",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2380488251",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2380488385",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2380488525",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2380488617",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2380488692",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2380488799",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2380489949",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2380490060",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2380490145",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2380490213",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2380490596",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2380490664",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2380490757",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2380490829",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2380490952",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2380491012",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2380491106",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2380491199",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2395886022",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2395886403",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2395886577",
    "https://www.vuokraovi.com/vuokra-asunnot/helsinki?haku=m2395886750",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2395886917",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2395887087",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2395887592",
    "https://www.vuokraovi.com/vuokra-asunnot/espoo?haku=m2395889130",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2395889360",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2395889464",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2395889614",
    "https://www.vuokraovi.com/vuokra-asunnot/vantaa?haku=m2395889757",
    # --- Turku & Tampere (added Oct 2026) ---
    # Kaikki / Vuokra: Turku 1-4+, Tampere 1-4+
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625550973",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625550981",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625550987",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625550993",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551000",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551007",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551016",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551024",
    # Heti vapaa / Vuokra: Turku 1-4+, Tampere 1-4+
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551031",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551042",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551053",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551058",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551068",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551072",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551080",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551086",
    # Kaikki / Asumisoikeus: Turku 1-4+, Tampere 1-4+
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551092",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551094",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551101",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551108",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551116",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551124",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551130",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551135",
    # Heti vapaa / Asumisoikeus: Turku 1-4+, Tampere 1-4+
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551140",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551148",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551156",
    "https://www.vuokraovi.com/vuokra-asunnot/turku?haku=m2625551169",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551174",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551182",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551190",
    "https://www.vuokraovi.com/vuokra-asunnot/tampere?haku=m2625551198",
    # --- 31 more cities with Avain rental / asumisoikeus properties (added Dec 2026) ---
    # Jyväskylä
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062347",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062351",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062354",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062360",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062367",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062372",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062381",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062387",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062391",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062400",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062403",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062412",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062415",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062423",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062429",
    "https://www.vuokraovi.com/vuokra-asunnot/jyvaskyla?haku=m2658062436",
    # Tuusula
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062443",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062448",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062458",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062464",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062468",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062471",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062480",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062484",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062490",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062497",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062500",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062507",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062514",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062520",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062524",
    "https://www.vuokraovi.com/vuokra-asunnot/tuusula?haku=m2658062533",
    # Lahti
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062545",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062550",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062561",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062565",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062567",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062570",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062580",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062585",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062589",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062594",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062596",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062601",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062608",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062615",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062619",
    "https://www.vuokraovi.com/vuokra-asunnot/lahti?haku=m2658062623",
    # Porvoo
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062631",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062637",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062642",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062647",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062650",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062655",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062661",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062667",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062672",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062675",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062682",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062688",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062695",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062696",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062700",
    "https://www.vuokraovi.com/vuokra-asunnot/porvoo?haku=m2658062706",
    # Kerava
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062713",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062718",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062725",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062732",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062740",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062746",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062752",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062757",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062762",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062770",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062772",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062777",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062783",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062792",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062795",
    "https://www.vuokraovi.com/vuokra-asunnot/kerava?haku=m2658062797",
    # Järvenpää
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062802",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062812",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062815",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062820",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062822",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062831",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062838",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062843",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062850",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062856",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062858",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062861",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062867",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062874",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062878",
    "https://www.vuokraovi.com/vuokra-asunnot/jarvenpaa?haku=m2658062883",
    # Joensuu
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062888",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062893",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062904",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062908",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062916",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062921",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062924",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062934",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062938",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062943",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062947",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062955",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062960",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062967",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062974",
    "https://www.vuokraovi.com/vuokra-asunnot/joensuu?haku=m2658062979",
    # Kuopio
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658062983",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658062987",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658062993",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063000",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063003",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063007",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063012",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063018",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063026",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063036",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063043",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063047",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063054",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063063",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063070",
    "https://www.vuokraovi.com/vuokra-asunnot/kuopio?haku=m2658063075",
    # Muurame
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063024",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063032",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063040",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063046",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063052",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063060",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063067",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063074",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063079",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063085",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063087",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063091",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063096",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063099",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063104",
    "https://www.vuokraovi.com/vuokra-asunnot/muurame?haku=m2658063109",
    # Nurmijärvi
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063115",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063122",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063128",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063137",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063144",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063150",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063155",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063162",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063168",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063177",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063181",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063190",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063193",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063203",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063212",
    "https://www.vuokraovi.com/vuokra-asunnot/nurmijarvi?haku=m2658063218",
    # Hyvinkää
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063226",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063231",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063238",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063244",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063246",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063254",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063263",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063273",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063278",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063283",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063287",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063291",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063297",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063302",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063309",
    "https://www.vuokraovi.com/vuokra-asunnot/hyvinkaa?haku=m2658063313",
    # Kirkkonummi
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063322",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063327",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063338",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063340",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063347",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063353",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063358",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063367",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063371",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063375",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063382",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063391",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063395",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063400",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063402",
    "https://www.vuokraovi.com/vuokra-asunnot/kirkkonummi?haku=m2658063410",
    # Sipoo
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063414",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063421",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063424",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063429",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063434",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063440",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063449",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063453",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063460",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063469",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063475",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063480",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063491",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063501",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063509",
    "https://www.vuokraovi.com/vuokra-asunnot/sipoo?haku=m2658063517",
    # Oulu
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063520",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063526",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063530",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063535",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063540",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063544",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063552",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063559",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063566",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063572",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063585",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063590",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063597",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063606",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063612",
    "https://www.vuokraovi.com/vuokra-asunnot/oulu?haku=m2658063617",
    # Vihti
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063620",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063625",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063630",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063634",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063641",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063647",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063654",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063663",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063667",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063677",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063682",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063688",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063697",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063702",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063706",
    "https://www.vuokraovi.com/vuokra-asunnot/vihti?haku=m2658063714",
    # Hämeenlinna
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063721",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063727",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063732",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063736",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063738",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063745",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063748",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063754",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063763",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063771",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063779",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063790",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063796",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063803",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063812",
    "https://www.vuokraovi.com/vuokra-asunnot/hameenlinna?haku=m2658063815",
    # Riihimäki
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063742",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063749",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063752",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063761",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063769",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063775",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063787",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063794",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063802",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063810",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063813",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063818",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063826",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063837",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063843",
    "https://www.vuokraovi.com/vuokra-asunnot/riihimaki?haku=m2658063849",
    # Kangasala
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063852",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063862",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063870",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063877",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063881",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063890",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063895",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063903",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063907",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063912",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063919",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063925",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063933",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063940",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063947",
    "https://www.vuokraovi.com/vuokra-asunnot/kangasala?haku=m2658063955",
    # Kotka
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658063961",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658063966",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658063972",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658063980",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658063984",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658063988",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658063996",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658064002",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658064008",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658064016",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658064021",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658064028",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658064034",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658064045",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658064050",
    "https://www.vuokraovi.com/vuokra-asunnot/kotka?haku=m2658064068",
    # Nokia
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064073",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064079",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064086",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064089",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064098",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064102",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064107",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064113",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064118",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064126",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064132",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064140",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064147",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064152",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064158",
    "https://www.vuokraovi.com/vuokra-asunnot/nokia?haku=m2658064164",
    # Rovaniemi
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064171",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064180",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064186",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064190",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064197",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064202",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064208",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064213",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064219",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064226",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064231",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064235",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064242",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064248",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064253",
    "https://www.vuokraovi.com/vuokra-asunnot/rovaniemi?haku=m2658064256",
    # Äänekoski
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064258",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064266",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064274",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064278",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064283",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064288",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064296",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064301",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064306",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064309",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064313",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064318",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064322",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064328",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064330",
    "https://www.vuokraovi.com/vuokra-asunnot/aanekoski?haku=m2658064333",
    # Pirkkala
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064341",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064344",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064348",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064356",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064360",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064365",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064370",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064373",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064376",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064380",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064388",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064393",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064397",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064401",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064405",
    "https://www.vuokraovi.com/vuokra-asunnot/pirkkala?haku=m2658064410",
    # Lohja
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064415",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064420",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064424",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064432",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064433",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064441",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064444",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064448",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064453",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064455",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064462",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064466",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064472",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064479",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064486",
    "https://www.vuokraovi.com/vuokra-asunnot/lohja?haku=m2658064491",
    # Laukaa
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064496",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064504",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064511",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064514",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064524",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064527",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064531",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064538",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064551",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064556",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064560",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064566",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064569",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064576",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064579",
    "https://www.vuokraovi.com/vuokra-asunnot/laukaa?haku=m2658064586",
    # Kaarina
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064592",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064599",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064604",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064613",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064622",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064628",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064636",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064642",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064648",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064654",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064659",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064664",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064670",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064675",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064681",
    "https://www.vuokraovi.com/vuokra-asunnot/kaarina?haku=m2658064686",
    # Hollola
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064690",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064693",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064700",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064711",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064719",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064724",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064732",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064738",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064741",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064749",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064751",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064765",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064772",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064775",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064782",
    "https://www.vuokraovi.com/vuokra-asunnot/hollola?haku=m2658064788",
    # Kempele
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064793",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064799",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064800",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064807",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064811",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064817",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064825",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064829",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064833",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064838",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064844",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064852",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064861",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064869",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064876",
    "https://www.vuokraovi.com/vuokra-asunnot/kempele?haku=m2658064884",
    # Mäntsälä
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064887",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064894",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064898",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064900",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064908",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064912",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064925",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064935",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064940",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064947",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064950",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064956",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064959",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064969",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064975",
    "https://www.vuokraovi.com/vuokra-asunnot/mantsala?haku=m2658064979",
    # Hamina
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658064984",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658064991",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658064999",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065004",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065016",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065024",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065032",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065034",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065037",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065044",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065047",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065053",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065056",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065060",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065061",
    "https://www.vuokraovi.com/vuokra-asunnot/hamina?haku=m2658065066",
    # Hattula
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065073",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065080",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065085",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065088",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065091",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065093",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065100",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065105",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065110",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065115",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065116",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065122",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065126",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065130",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065134",
    "https://www.vuokraovi.com/vuokra-asunnot/hattula?haku=m2658065139",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "fi-FI,fi;q=0.9,en;q=0.8",
}
MIN_SUCCESS_SHARE = 0.95  # below this, nothing is saved and the run fails (GitHub then emails a failure notice)
session = requests.Session()
session.headers.update(HEADERS)


def scrape_count(url, tries=3):
    """Return (count as text, None) or (None, reason). Retries with a growing pause."""
    reason = None
    for attempt in range(1, tries + 1):
        try:
            response = session.get(url, timeout=20)
            if response.status_code == 200:
                element = BeautifulSoup(response.text, "html.parser").find(id="searchResultCount")
                if element:
                    # Remove spaces (Finnish number formatting uses spaces as thousands separator)
                    count = element.text.strip().replace("\xa0", "").replace(" ", "")
                    if count.isdigit():
                        return count, None
                    reason = f"unexpected count text {count!r}"
                else:
                    title = re.search(r"<title[^>]*>(.*?)</title>", response.text, re.S | re.I)
                    reason = f"no searchResultCount (title: {title.group(1).strip()[:80] if title else '-'}, {len(response.text)} bytes)"
            else:
                reason = f"HTTP {response.status_code}"
        except Exception as e:
            reason = f"{type(e).__name__}: {e}"
        if attempt < tries:
            time.sleep(5 * attempt)
    return None, reason


def get_sheet():
    scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
    # In GitHub Actions, credentials are stored as a secret and written to a file
    creds_json = os.environ.get("GOOGLE_CREDENTIALS")
    if creds_json:
        creds_dict = json.loads(creds_json)
        creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    else:
        creds = Credentials.from_service_account_file(CREDS_FILE, scopes=scopes)
    client = gspread.authorize(creds)
    sheet = client.open(SHEET_NAME).sheet1
    return sheet


def main():
    today = date.today().strftime("%d.%m.%Y")
    print(f"Running scrape for {today}")

    sheet = get_sheet()

    # Add header row if sheet is empty
    if sheet.row_count == 0 or sheet.cell(1, 1).value is None:
        sheet.append_row(["QueryDate", "URL", "Vacancy"])

    # Check if today's data already exists
    existing = sheet.col_values(1)
    if today in existing:
        print(f"Data for {today} already exists. Skipping.")
        return

    rows, failed = [], []
    for url in URLS:
        count, reason = scrape_count(url)
        print(f"{url} -> {count if count is not None else 'FAILED: ' + reason}")
        if count is None:
            failed.append((url, reason))
        else:
            rows.append([today, url, int(count)])
        time.sleep(1)  # Be polite, don't hammer the server

    share = len(rows) / len(URLS)
    if failed:
        print(f"\n{len(failed)} of {len(URLS)} searches failed. First reasons:")
        for url, reason in failed[:5]:
            print(f"  {url}: {reason}")
    if share < MIN_SUCCESS_SHARE:
        # Save nothing, so the date stays free for a rerun, and fail the run so GitHub sends a failure email
        print(f"\nERROR: only {len(rows)}/{len(URLS)} counts read ({share:.0%}). Nothing was saved. Rerun the workflow later.")
        sys.exit(1)

    sheet.append_rows(rows)
    print(f"Done! Appended {len(rows)} rows" + (f" ({len(failed)} searches missing this week)." if failed else "."))


if __name__ == "__main__":
    main()
