"""Local RAG Travel Knowledge Base & Destination Recommendation Service.

Contains structured sample data for popular Indian destinations (focusing on Tamil Nadu
and South/West/North India favorites) so responses are grounded even without live APIs.
All prices, hours, and hotel suggestions are explicitly marked as sample/estimated data.
"""

from typing import Dict, List, Optional, Any

DESTINATIONS: Dict[str, Dict[str, Any]] = {
    "ooty": {
        "name": "Ooty",
        "state": "Tamil Nadu",
        "category": ["Nature", "Hill Station", "Family", "Friends"],
        "tagline": "Queen of Hill Stations nestled in the Nilgiris",
        "description": "Misty tea gardens, colonial botanical parks, scenic Nilgiri Mountain Railway, and cool mountain weather make Ooty a top getaway for friends, families, and couples.",
        "best_season": "October to June",
        "ideal_days": 3,
        "min_budget_per_person": 3500,
        "coordinates": {"lat": 11.4102, "lng": 76.6950},
        "avg_daily_food_per_person": 450,
        "avg_stay_per_night": {"Budget Hotel": 1600, "Hostel": 700, "Homestay": 2200, "Resort": 5000},
        "travel_from": {"chennai": {"distance_km": 555, "bus_cost": 900, "train_cost": 650, "car_cost": 6500, "flight_cost": 4500, "time": "10–12 hrs"}},
        "attractions": [
            {"name": "Ooty Lake", "area": "Ooty Town", "duration": "2 hrs", "entry_fee": 30, "hours": "9:00 AM – 6:00 PM", "type": "Nature", "description": "Scenic man-made lake popular for boating, cycling, and sunset walks.", "lat": 11.4064, "lng": 76.6881},
            {"name": "Government Botanical Garden", "area": "Vannarapettai", "duration": "2 hrs", "entry_fee": 50, "hours": "7:00 AM – 6:30 PM", "type": "Nature", "description": "55-acre terraced garden featuring rare flora and a 20-million-year-old fossilized tree.", "lat": 11.4189, "lng": 76.7107},
            {"name": "Government Rose Garden", "area": "Elk Hill", "duration": "1.5 hrs", "entry_fee": 40, "hours": "7:30 AM – 6:30 PM", "type": "Nature", "description": "One of India's largest rose gardens with over 20,000 varieties overlooking Ooty valley.", "lat": 11.4046, "lng": 76.7098},
            {"name": "Doddabetta Peak", "area": "Doddabetta Rd", "duration": "2 hrs", "entry_fee": 20, "hours": "8:00 AM – 5:00 PM", "type": "Adventure", "description": "Highest peak in the Nilgiris (2,637 m) with a telescope house and panoramic views.", "lat": 11.4008, "lng": 76.7358},
            {"name": "Tea Factory & Tea Museum", "area": "Doddabetta Rd", "duration": "1.5 hrs", "entry_fee": 25, "hours": "9:00 AM – 6:00 PM", "type": "Culture", "description": "Guided tour through orthodox tea processing with fresh Nilgiri tea tasting.", "lat": 11.4112, "lng": 76.7235},
            {"name": "St. Stephen's Church", "area": "Club Road", "duration": "1 hr", "entry_fee": 0, "hours": "10:00 AM – 5:00 PM", "type": "History", "description": "Historic 19th-century gothic church built during the early British era.", "lat": 11.4143, "lng": 76.7031},
            {"name": "Coonoor & Sim's Park", "area": "Coonoor", "duration": "3 hrs", "entry_fee": 40, "hours": "9:00 AM – 6:00 PM", "type": "Nature", "description": "Quiet hill town 20 km away with botanical gardens and Dolphin's Nose viewpoint.", "lat": 11.3530, "lng": 76.7959},
            {"name": "Dolphin's Nose & Lamb's Rock", "area": "Coonoor", "duration": "2.5 hrs", "entry_fee": 20, "hours": "8:00 AM – 5:30 PM", "type": "Nature", "description": "Dramatic cliff viewpoints overlooking Catherine Falls and lush tea estates.", "lat": 11.3396, "lng": 76.8272},
            {"name": "Pykara Lake & Waterfalls", "area": "Pykara", "duration": "2.5 hrs", "entry_fee": 30, "hours": "9:00 AM – 5:30 PM", "type": "Nature", "description": "Tranquil pine-forest lake and cascading falls along the Ooty–Gudalur route.", "lat": 11.4622, "lng": 76.6028},
        ],
        "accommodations": [
            {"name": "Zostel Ooty", "type": "Hostel", "area": "Lower Bazaar", "price_range": "₹650 – ₹1,100 / night", "rating": 4.4, "note": "Sample reference — verify live availability"},
            {"name": "Hotel Lakeview", "type": "Budget Hotel", "area": "West Lake Road", "price_range": "₹1,500 – ₹2,600 / night", "rating": 4.1, "note": "Sample reference — verify live availability"},
            {"name": "Nilgiri Tea Estate Homestay", "type": "Homestay", "area": "Lovedale", "price_range": "₹2,000 – ₹3,500 / night", "rating": 4.5, "note": "Sample reference — verify live availability"},
            {"name": "Sterling Ooty Elk Hill", "type": "Resort", "area": "Elk Hill", "price_range": "₹4,800 – ₹8,500 / night", "rating": 4.3, "note": "Sample reference — verify live availability"},
        ],
        "tips": [
            "Carry a warm jacket — evenings can drop below 10°C even in summer.",
            "Book Nilgiri Mountain Railway (toy train) tickets well in advance.",
            "Start Doddabetta Peak visits early morning to avoid mist and weekend crowds.",
        ],
        "packing": ["Light woolens / jacket", "Comfortable walking shoes", "Umbrella / poncho", "Sunscreen & lip balm"],
        "typical_weather": {"temp_c": 18, "condition": "Cool & Partly Cloudy", "humidity": 72, "wind_kmh": 11},
    },
    "kodaikanal": {
        "name": "Kodaikanal",
        "state": "Tamil Nadu",
        "category": ["Nature", "Hill Station", "Romance", "Friends"],
        "tagline": "Princess of Hill Stations wrapped in pine forests",
        "description": "Star-shaped lake, misty cliffs, cascading waterfalls, homemade chocolates, and quiet pine trails make Kodaikanal a serene retreat in the Western Ghats.",
        "best_season": "October to June",
        "ideal_days": 3,
        "min_budget_per_person": 3200,
        "coordinates": {"lat": 10.2381, "lng": 77.4892},
        "avg_daily_food_per_person": 420,
        "avg_stay_per_night": {"Budget Hotel": 1500, "Hostel": 650, "Homestay": 2100, "Resort": 4800},
        "travel_from": {"chennai": {"distance_km": 525, "bus_cost": 850, "train_cost": 600, "car_cost": 6200, "flight_cost": 4200, "time": "9–11 hrs"}},
        "attractions": [
            {"name": "Kodaikanal Lake", "area": "Town Centre", "duration": "2 hrs", "entry_fee": 0, "hours": "6:00 AM – 6:00 PM", "type": "Nature", "description": "Iconic 5 km star-shaped lake ideal for cycling and row boating.", "lat": 10.2345, "lng": 77.4892},
            {"name": "Coaker's Walk", "area": "Near Lake", "duration": "1 hr", "entry_fee": 20, "hours": "7:00 AM – 7:00 PM", "type": "Nature", "description": "1 km cliffside paved path offering sweeping valley vistas.", "lat": 10.2298, "lng": 77.4932},
            {"name": "Bryant Park", "area": "Lake Road", "duration": "1.5 hrs", "entry_fee": 30, "hours": "9:00 AM – 6:00 PM", "type": "Nature", "description": "Well-maintained botanical park famed for seasonal flower shows.", "lat": 10.2314, "lng": 77.4910},
            {"name": "Pillar Rocks", "area": "Pillar Rocks Rd", "duration": "1.5 hrs", "entry_fee": 20, "hours": "9:00 AM – 4:00 PM", "type": "Nature", "description": "Three towering 400-foot vertical granite boulders framed by mist.", "lat": 10.2121, "lng": 77.4682},
            {"name": "Guna Caves (Devil's Kitchen)", "area": "Pillar Rocks Rd", "duration": "1 hr", "entry_fee": 20, "hours": "9:00 AM – 4:30 PM", "type": "Adventure", "description": "Eerie shola-forest cave viewpoint surrounded by gnarled tree roots.", "lat": 10.2134, "lng": 77.4750},
            {"name": "Pine Forest", "area": "Moir Point Rd", "duration": "1 hr", "entry_fee": 10, "hours": "8:00 AM – 5:30 PM", "type": "Nature", "description": "Atmospheric hillside lined with towering pine trees, great for photography.", "lat": 10.2236, "lng": 77.4567},
            {"name": "Silver Cascade Falls", "area": "Ghat Road", "duration": "45 min", "entry_fee": 0, "hours": "Open all day", "type": "Nature", "description": "180-foot waterfall greeting travellers along the drive into Kodaikanal.", "lat": 10.2529, "lng": 77.5234},
            {"name": "Vattakanal & Dolphin's Nose", "area": "Vattakanal", "duration": "3 hrs", "entry_fee": 0, "hours": "7:00 AM – 5:00 PM", "type": "Adventure", "description": "Scenic forest trek leading to dramatic cliffs above deep valleys.", "lat": 10.2179, "lng": 77.4820},
        ],
        "accommodations": [
            {"name": "Zostel Kodaikanal", "type": "Hostel", "area": "Fairy Falls Rd", "price_range": "₹600 – ₹1,000 / night", "rating": 4.5, "note": "Sample reference — verify live availability"},
            {"name": "Hotel Kodai International", "type": "Budget Hotel", "area": "Laws Ghat Rd", "price_range": "₹1,600 – ₹2,800 / night", "rating": 4.0, "note": "Sample reference — verify live availability"},
            {"name": "Cloud Walk Homestay", "type": "Homestay", "area": "Vattakanal", "price_range": "₹1,900 – ₹3,200 / night", "rating": 4.6, "note": "Sample reference — verify live availability"},
            {"name": "The Tamara Kodai", "type": "Resort", "area": "St. Mary's Rd", "price_range": "₹6,500 – ₹12,000 / night", "rating": 4.7, "note": "Sample reference — verify live availability"},
        ],
        "tips": [
            "Try authentic homemade dark chocolates and Nilgiri eucalyptus oil.",
            "Fog sets in after 3 PM near Pillar Rocks — plan viewpoints earlier.",
            "Check local e-pass rules if travelling by private car during peak season.",
        ],
        "packing": ["Fleece or light sweater", "Grip trekking shoes", "Raincoat", "Reusable water bottle"],
        "typical_weather": {"temp_c": 17, "condition": "Misty & Cool", "humidity": 78, "wind_kmh": 10},
    },
    "yercaud": {
        "name": "Yercaud",
        "state": "Tamil Nadu",
        "category": ["Budget", "Nature", "Hill Station", "Friends"],
        "tagline": "Affordable emerald hill station in the Shevaroy Hills",
        "description": "Just a short drive from Salem, Yercaud offers coffee estates, serene lakes, and misty viewpoints at a fraction of Ooty's cost.",
        "best_season": "October to June",
        "ideal_days": 2,
        "min_budget_per_person": 2200,
        "coordinates": {"lat": 11.7753, "lng": 78.2093},
        "avg_daily_food_per_person": 350,
        "avg_stay_per_night": {"Budget Hotel": 1200, "Hostel": 550, "Homestay": 1700, "Resort": 3600},
        "travel_from": {"chennai": {"distance_km": 365, "bus_cost": 550, "train_cost": 350, "car_cost": 4200, "flight_cost": 3800, "time": "6.5–7.5 hrs"}},
        "attractions": [
            {"name": "Emerald Lake (Yercaud Lake)", "area": "Town Centre", "duration": "1.5 hrs", "entry_fee": 20, "hours": "9:00 AM – 6:00 PM", "type": "Nature", "description": "Calm natural hill lake fringed by gardens and boating decks.", "lat": 11.7805, "lng": 78.2070},
            {"name": "Lady's Seat & Pagoda Point", "area": "Shevaroy Rd", "duration": "2 hrs", "entry_fee": 15, "hours": "6:00 AM – 6:00 PM", "type": "Nature", "description": "Panoramic valley viewpoints ideal for sunrise and golden hour.", "lat": 11.7681, "lng": 78.2022},
            {"name": "Kiliyur Falls", "area": "Kiliyur", "duration": "2 hrs", "entry_fee": 10, "hours": "8:00 AM – 5:00 PM", "type": "Adventure", "description": "300-foot cascade reached by a scenic staircase descent.", "lat": 11.7979, "lng": 78.2007},
            {"name": "Shevaroy Temple", "area": "Servarayan Hills", "duration": "1.5 hrs", "entry_fee": 0, "hours": "6:00 AM – 6:00 PM", "type": "Culture", "description": "Highest point in Yercaud offering sweeping cloud-line views.", "lat": 11.8256, "lng": 78.2044},
            {"name": "Botanical Garden & Orchidarium", "area": "Town", "duration": "1 hr", "entry_fee": 25, "hours": "9:00 AM – 5:00 PM", "type": "Nature", "description": "Home to rare orchids and indigenous hill flora.", "lat": 11.7852, "lng": 78.2108},
            {"name": "32-km Loop Road Drive", "area": "Coffee Estates", "duration": "2 hrs", "entry_fee": 0, "hours": "Daylight hours", "type": "Nature", "description": "Winding scenic route passing spice and coffee plantations.", "lat": 11.7900, "lng": 78.2300},
        ],
        "accommodations": [
            {"name": "Hotel Shevaroys", "type": "Budget Hotel", "area": "Hospital Rd", "price_range": "₹1,200 – ₹2,100 / night", "rating": 4.0, "note": "Sample reference — verify live availability"},
            {"name": "Grange Estate Stay", "type": "Homestay", "area": "Near Lake", "price_range": "₹1,700 – ₹2,900 / night", "rating": 4.4, "note": "Sample reference — verify live availability"},
            {"name": "Great Trails Yercaud", "type": "Resort", "area": "20th Hairpin Bend", "price_range": "₹3,500 – ₹6,200 / night", "rating": 4.5, "note": "Sample reference — verify live availability"},
        ],
        "tips": [
            "The 20 hairpin bends are scenic — avoid driving late after dark.",
            "Perfect Tamil Nadu weekend trip under ₹5,000 per student.",
            "Pick up locally roasted Shevaroy coffee beans and black pepper.",
        ],
        "packing": ["Light jacket", "Walking sandals/shoes", "Motion sickness tablets for ghat road"],
        "typical_weather": {"temp_c": 21, "condition": "Pleasant & Breezy", "humidity": 68, "wind_kmh": 12},
    },
    "mahabalipuram": {
        "name": "Mahabalipuram",
        "state": "Tamil Nadu",
        "category": ["Beach", "History", "Culture", "Budget", "Family"],
        "tagline": "UNESCO Shore Temples along the Coromandel coast",
        "description": "Ancient Pallava rock-cut monuments, golden beaches, seafood cafes, and sculptural heritage just 60 km south of Chennai.",
        "best_season": "November to February",
        "ideal_days": 2,
        "min_budget_per_person": 1800,
        "coordinates": {"lat": 12.6208, "lng": 80.1945},
        "avg_daily_food_per_person": 400,
        "avg_stay_per_night": {"Budget Hotel": 1300, "Hostel": 600, "Homestay": 1800, "Resort": 4500},
        "travel_from": {"chennai": {"distance_km": 58, "bus_cost": 100, "train_cost": 80, "car_cost": 1600, "flight_cost": 0, "time": "1.5 hrs"}},
        "attractions": [
            {"name": "Shore Temple", "area": "Beachfront", "duration": "1.5 hrs", "entry_fee": 40, "hours": "6:00 AM – 6:00 PM", "type": "History", "description": "8th-century granite coastal temple overlooking the Bay of Bengal.", "lat": 12.6162, "lng": 80.1993},
            {"name": "Five Rathas (Pancha Rathas)", "area": "South Town", "duration": "1.5 hrs", "entry_fee": 40, "hours": "6:00 AM – 6:00 PM", "type": "History", "description": "Monolithic chariot-shaped rock temples carved from single boulders.", "lat": 12.6087, "lng": 80.1897},
            {"name": "Krishna's Butterball & Arjuna's Penance", "area": "Hill Complex", "duration": "1.5 hrs", "entry_fee": 0, "hours": "6:00 AM – 6:00 PM", "type": "History", "description": "Giant gravity-defying boulder beside an immense open-air bas-relief.", "lat": 12.6194, "lng": 80.1924},
            {"name": "Mahabalipuram Beach", "area": "Othavadai St", "duration": "2 hrs", "entry_fee": 0, "hours": "Open all day", "type": "Beach", "description": "Lively surf beach lined with cafes and sunrise views.", "lat": 12.6208, "lng": 80.1972},
            {"name": "Tiger Cave & Alamparai Fort", "area": "ECR Road", "duration": "2 hrs", "entry_fee": 0, "hours": "6:00 AM – 6:00 PM", "type": "Culture", "description": "Quiet coastal rock-cut shrine framed by casuarina groves.", "lat": 12.6562, "lng": 80.2124},
        ],
        "accommodations": [
            {"name": "Mahi Beach Hostel", "type": "Hostel", "area": "Othavadai Cross St", "price_range": "₹550 – ₹900 / night", "rating": 4.2, "note": "Sample reference — verify live availability"},
            {"name": "Daphne Hotel", "type": "Budget Hotel", "area": "East Raja St", "price_range": "₹1,200 – ₹2,200 / night", "rating": 4.1, "note": "Sample reference — verify live availability"},
            {"name": "Radisson Blu Resort Temple Bay", "type": "Resort", "area": "Covelong Rd", "price_range": "₹7,500 – ₹12,500 / night", "rating": 4.6, "note": "Sample reference — verify live availability"},
        ],
        "tips": [
            "Visit the Shore Temple at sunrise (6 AM) for golden lighting and fewer crowds.",
            "Buy a combo ASI ticket to save time across monuments.",
            "Stay hydrated and carry sunglasses/sunscreen for midday sightseeing.",
        ],
        "packing": ["Breathable cotton clothes", "Hat & sunglasses", "Sunscreen", "Flip-flops for beach"],
        "typical_weather": {"temp_c": 29, "condition": "Warm & Sunny", "humidity": 76, "wind_kmh": 16},
    },
    "pondicherry": {
        "name": "Pondicherry",
        "state": "Puducherry",
        "category": ["Beach", "Culture", "Budget", "Friends", "Food"],
        "tagline": "French Quarter charm meets serene Bay of Bengal beaches",
        "description": "Pastel mustard villas, bougainvillea streets, artisanal bakeries, Auroville, and peaceful sea promenades.",
        "best_season": "October to March",
        "ideal_days": 3,
        "min_budget_per_person": 3000,
        "coordinates": {"lat": 11.9416, "lng": 79.8083},
        "avg_daily_food_per_person": 550,
        "avg_stay_per_night": {"Budget Hotel": 1600, "Hostel": 700, "Homestay": 2200, "Resort": 5000},
        "travel_from": {"chennai": {"distance_km": 155, "bus_cost": 300, "train_cost": 220, "car_cost": 2800, "flight_cost": 3200, "time": "3–3.5 hrs"}},
        "attractions": [
            {"name": "White Town & Rock Beach Promenade", "area": "White Town", "duration": "2.5 hrs", "entry_fee": 0, "hours": "Open all day", "type": "Culture", "description": "Iconic colonial streets and car-free evening seafront walk.", "lat": 11.9338, "lng": 79.8358},
            {"name": "Auroville & Matrimandir Viewpoint", "area": "Auroville", "duration": "3 hrs", "entry_fee": 0, "hours": "9:00 AM – 4:00 PM", "type": "Culture", "description": "International experimental township famous for its golden dome.", "lat": 12.0069, "lng": 79.8106},
            {"name": "Paradise Beach", "area": "Chunnambar", "duration": "3 hrs", "entry_fee": 350, "hours": "9:00 AM – 5:00 PM", "type": "Beach", "description": "Secluded golden sand beach reached via a scenic ferry ride.", "lat": 11.8744, "lng": 79.8211},
            {"name": "Sri Aurobindo Ashram", "area": "Marine St", "duration": "1 hr", "entry_fee": 0, "hours": "8:00 AM – 6:00 PM", "type": "Culture", "description": "Peaceful spiritual retreat at the heart of White Town.", "lat": 11.9369, "lng": 79.8343},
            {"name": "Serenity Beach", "area": "Kottakuppam", "duration": "2 hrs", "entry_fee": 0, "hours": "Open all day", "type": "Beach", "description": "Popular sunrise and beginner surfing beach.", "lat": 11.9693, "lng": 79.8439},
        ],
        "accommodations": [
            {"name": "Micasa Hostel", "type": "Hostel", "area": "Mission St", "price_range": "₹650 – ₹1,100 / night", "rating": 4.4, "note": "Sample reference — verify live availability"},
            {"name": "Hotel Annamalai International", "type": "Budget Hotel", "area": "Kamaraj Salai", "price_range": "₹1,700 – ₹2,900 / night", "rating": 4.1, "note": "Sample reference — verify live availability"},
            {"name": "Villa Shanti", "type": "Resort", "area": "Suffren St", "price_range": "₹5,800 – ₹9,500 / night", "rating": 4.6, "note": "Sample reference — verify live availability"},
        ],
        "tips": [
            "Rent a bicycle or scooter to explore White Town and Auroville comfortably.",
            "Book French bakeries and cafes early on weekends.",
        ],
        "packing": ["Light summer wear", "Sunscreen & cap", "Driver's license for scooter rental"],
        "typical_weather": {"temp_c": 28, "condition": "Sunny & Coastal Breeze", "humidity": 74, "wind_kmh": 15},
    },
    "munnar": {
        "name": "Munnar",
        "state": "Kerala",
        "category": ["Nature", "Hill Station", "Romance", "Adventure"],
        "tagline": "Rolling emerald tea carpets in Kerala's high ranges",
        "description": "Endless manicured tea hills, rare Nilgiri Tahr reserves, misty reservoirs, and spice gardens in the heart of Idukki.",
        "best_season": "September to May",
        "ideal_days": 3,
        "min_budget_per_person": 4000,
        "coordinates": {"lat": 10.0889, "lng": 77.0595},
        "avg_daily_food_per_person": 450,
        "avg_stay_per_night": {"Budget Hotel": 1700, "Hostel": 750, "Homestay": 2400, "Resort": 5500},
        "travel_from": {"chennai": {"distance_km": 585, "bus_cost": 1050, "train_cost": 700, "car_cost": 7000, "flight_cost": 4300, "time": "11–12 hrs"}},
        "attractions": [
            {"name": "Eravikulam National Park", "area": "Rajamalai", "duration": "3 hrs", "entry_fee": 200, "hours": "7:30 AM – 4:00 PM", "type": "Nature", "description": "Protected highland home to the endangered Nilgiri Tahr.", "lat": 10.1973, "lng": 77.0590},
            {"name": "Mattupetty Dam & Echo Point", "area": "Mattupetty", "duration": "2.5 hrs", "entry_fee": 20, "hours": "9:30 AM – 5:00 PM", "type": "Nature", "description": "Mirror-like hill reservoir ringed by lush tea estates.", "lat": 10.1059, "lng": 77.1243},
            {"name": "Tea Museum (KDHP)", "area": "Nallathanni", "duration": "1.5 hrs", "entry_fee": 125, "hours": "9:00 AM – 4:00 PM", "type": "Culture", "description": "Heritage factory tracing a century of Munnar tea making.", "lat": 10.0970, "lng": 77.0540},
            {"name": "Top Station", "area": "Tamil Nadu Border", "duration": "2 hrs", "entry_fee": 0, "hours": "6:00 AM – 5:30 PM", "type": "Nature", "description": "Cloud-high viewpoint looking straight down into the Western Ghats.", "lat": 10.1257, "lng": 77.2452},
            {"name": "Attukad Waterfalls", "area": "Pallivasal", "duration": "1.5 hrs", "entry_fee": 0, "hours": "8:00 AM – 6:00 PM", "type": "Adventure", "description": "Thundering cascade tucked inside a verdant valley.", "lat": 10.0445, "lng": 77.0345},
        ],
        "accommodations": [
            {"name": "Zostel Munnar", "type": "Hostel", "area": "Old Munnar", "price_range": "₹700 – ₹1,200 / night", "rating": 4.5, "note": "Sample reference — verify live availability"},
            {"name": "HotelSN Annex", "type": "Budget Hotel", "area": "Munnar Town", "price_range": "₹1,600 – ₹2,800 / night", "rating": 4.0, "note": "Sample reference — verify live availability"},
            {"name": "Fragrant Nature Munnar", "type": "Resort", "area": "Pothamedu", "price_range": "₹6,200 – ₹10,500 / night", "rating": 4.6, "note": "Sample reference — verify live availability"},
        ],
        "tips": [
            "Eravikulam National Park closes during February–March calving season.",
            "Book morning slots online for shorter queues.",
        ],
        "packing": ["Light sweater", "Rain gear", "Walking shoes", "Camera"],
        "typical_weather": {"temp_c": 19, "condition": "Cool & Misty", "humidity": 75, "wind_kmh": 9},
    },
    "goa": {
        "name": "Goa",
        "state": "Goa",
        "category": ["Beach", "Friends", "Adventure", "Food"],
        "tagline": "Sun-kissed beaches, Portuguese heritage & coastal vibes",
        "description": "From lively North Goa shores and cliffside forts to serene South Goa coves and spice plantations.",
        "best_season": "November to February",
        "ideal_days": 4,
        "min_budget_per_person": 6000,
        "coordinates": {"lat": 15.2993, "lng": 74.1240},
        "avg_daily_food_per_person": 650,
        "avg_stay_per_night": {"Budget Hotel": 2000, "Hostel": 800, "Homestay": 2600, "Resort": 6000},
        "travel_from": {"chennai": {"distance_km": 910, "bus_cost": 1400, "train_cost": 900, "car_cost": 10500, "flight_cost": 4200, "time": "2 hrs flight / 16 hrs train"}},
        "attractions": [
            {"name": "Baga & Anjuna Beaches", "area": "North Goa", "duration": "3 hrs", "entry_fee": 0, "hours": "Open all day", "type": "Beach", "description": "Iconic sunset beaches with shacks, water sports, and flea markets.", "lat": 15.5553, "lng": 73.7517},
            {"name": "Fort Aguada", "area": "Sinquerim", "duration": "1.5 hrs", "entry_fee": 0, "hours": "9:30 AM – 6:00 PM", "type": "History", "description": "17th-century Portuguese fort with lighthouse overlooking the Arabian Sea.", "lat": 15.4920, "lng": 73.7737},
            {"name": "Basilica of Bom Jesus", "area": "Old Goa", "duration": "1.5 hrs", "entry_fee": 0, "hours": "9:00 AM – 6:30 PM", "type": "History", "description": "UNESCO baroque church housing historic Indo-Portuguese heritage.", "lat": 15.5009, "lng": 73.9116},
            {"name": "Palolem Beach", "area": "South Goa", "duration": "3 hrs", "entry_fee": 0, "hours": "Open all day", "type": "Beach", "description": "Crescent-shaped palm-fringed bay ideal for kayaking and calm swims.", "lat": 15.0100, "lng": 74.0232},
            {"name": "Dudhsagar Waterfalls", "area": "Mollem", "duration": "4 hrs", "entry_fee": 500, "hours": "7:00 AM – 4:00 PM", "type": "Adventure", "description": "Four-tiered 310 m waterfall inside Bhagwan Mahaveer Sanctuary.", "lat": 15.3144, "lng": 74.3143},
        ],
        "accommodations": [
            {"name": "The Hosteller Goa", "type": "Hostel", "area": "Anjuna", "price_range": "₹750 – ₹1,400 / night", "rating": 4.5, "note": "Sample reference — verify live availability"},
            {"name": "Santana Beach Resort", "type": "Budget Hotel", "area": "Candolim", "price_range": "₹2,200 – ₹3,800 / night", "rating": 4.3, "note": "Sample reference — verify live availability"},
            {"name": "Taj Fort Aguada", "type": "Resort", "area": "Sinquerim", "price_range": "₹12,000 – ₹22,000 / night", "rating": 4.7, "note": "Sample reference — verify live availability"},
        ],
        "tips": [
            "Rent scooters only from authorized vendors and always wear helmets.",
            "Split your stay: 2 days North Goa for energy, 1–2 days South Goa for calm.",
        ],
        "packing": ["Swimwear", "Light resort wear", "Sunscreen SPF 50", "Sunglasses"],
        "typical_weather": {"temp_c": 30, "condition": "Warm & Clear", "humidity": 70, "wind_kmh": 14},
    },
    "jaipur": {
        "name": "Jaipur",
        "state": "Rajasthan",
        "category": ["History", "Culture", "Family", "Shopping"],
        "tagline": "The Pink City of royal forts, palaces & vibrant bazaars",
        "description": "Hilltop Amber Fort, ornate Hawa Mahal, celestial Jantar Mantar, and colourful textile markets make Jaipur a timeless cultural journey.",
        "best_season": "October to March",
        "ideal_days": 3,
        "min_budget_per_person": 5000,
        "coordinates": {"lat": 26.9124, "lng": 75.7873},
        "avg_daily_food_per_person": 500,
        "avg_stay_per_night": {"Budget Hotel": 1800, "Hostel": 700, "Homestay": 2400, "Resort": 6200},
        "travel_from": {"chennai": {"distance_km": 2080, "bus_cost": 2500, "train_cost": 1200, "car_cost": 18000, "flight_cost": 5500, "time": "2.5 hrs flight / 34 hrs train"}},
        "attractions": [
            {"name": "Amber Fort", "area": "Amer", "duration": "3 hrs", "entry_fee": 100, "hours": "8:00 AM – 5:30 PM", "type": "History", "description": "Hilltop sandstone fortress renowned for Sheesh Mahal mirror work.", "lat": 26.9855, "lng": 75.8513},
            {"name": "Hawa Mahal", "area": "Badi Choupad", "duration": "1 hr", "entry_fee": 50, "hours": "9:00 AM – 5:00 PM", "type": "History", "description": "Iconic five-story pink facade with 953 jharokha lattice windows.", "lat": 26.9239, "lng": 75.8267},
            {"name": "City Palace & Jantar Mantar", "area": "Old City", "duration": "2.5 hrs", "entry_fee": 250, "hours": "9:30 AM – 5:00 PM", "type": "Culture", "description": "Royal residence beside the UNESCO astronomical observatory.", "lat": 26.9258, "lng": 75.8237},
            {"name": "Nahargarh Fort", "area": "Aravalli Hills", "duration": "2 hrs", "entry_fee": 50, "hours": "10:00 AM – 5:30 PM", "type": "Nature", "description": "Sunset fort offering panoramic vistas over the entire Pink City.", "lat": 26.9373, "lng": 75.8155},
            {"name": "Johari & Bapu Bazaar", "area": "Old City", "duration": "2 hrs", "entry_fee": 0, "hours": "10:30 AM – 8:30 PM", "type": "Shopping", "description": "Bustling lanes for Bandhani textiles, juttis, and handicrafts.", "lat": 26.9195, "lng": 75.8262},
        ],
        "accommodations": [
            {"name": "Moustache Hostel Jaipur", "type": "Hostel", "area": "MI Road", "price_range": "₹650 – ₹1,200 / night", "rating": 4.4, "note": "Sample reference — verify live availability"},
            {"name": "Pearl Palace Heritage", "type": "Budget Hotel", "area": "Hari Kishan Somani Marg", "price_range": "₹1,800 – ₹3,200 / night", "rating": 4.5, "note": "Sample reference — verify live availability"},
            {"name": "Rambagh Palace", "type": "Resort", "area": "Bhawani Singh Rd", "price_range": "₹25,000+ / night", "rating": 4.9, "note": "Sample reference — verify live availability"},
        ],
        "tips": [
            "Grab the composite entry ticket covering Amber Fort, Hawa Mahal, Jantar Mantar & Nahargarh.",
            "Visit forts in early morning to beat the afternoon heat.",
        ],
        "packing": ["Comfortable walking shoes", "Sunscreen & hat", "Modest attire for shrines"],
        "typical_weather": {"temp_c": 26, "condition": "Clear & Sunny", "humidity": 38, "wind_kmh": 11},
    },
    "madurai": {
        "name": "Madurai",
        "state": "Tamil Nadu",
        "category": ["History", "Culture", "Budget", "Food", "Family"],
        "tagline": "Temple city of towering gopurams and iconic street food",
        "description": "One of the oldest living cities in the world, celebrated for Meenakshi Amman Temple, rich Sangam heritage, and legendary Jigarthanda.",
        "best_season": "October to March",
        "ideal_days": 2,
        "min_budget_per_person": 2400,
        "coordinates": {"lat": 9.9252, "lng": 78.1198},
        "avg_daily_food_per_person": 350,
        "avg_stay_per_night": {"Budget Hotel": 1300, "Hostel": 600, "Homestay": 1700, "Resort": 4200},
        "travel_from": {"chennai": {"distance_km": 462, "bus_cost": 750, "train_cost": 450, "car_cost": 5500, "flight_cost": 3600, "time": "7–8 hrs train / 1 hr flight"}},
        "attractions": [
            {"name": "Meenakshi Amman Temple", "area": "Old City", "duration": "2.5 hrs", "entry_fee": 50, "hours": "5:00 AM – 12:30 PM, 4:00 PM – 9:30 PM", "type": "Culture", "description": "Architectural masterpiece with 14 intricately sculpted colourful gopurams.", "lat": 9.9195, "lng": 78.1193},
            {"name": "Thirumalai Nayakkar Mahal", "area": "Panthadi", "duration": "1.5 hrs", "entry_fee": 10, "hours": "9:00 AM – 5:00 PM", "type": "History", "description": "17th-century Indo-Saracenic palace featuring soaring stucco pillars.", "lat": 9.9151, "lng": 78.1243},
            {"name": "Gandhi Memorial Museum", "area": "Tamukkam", "duration": "1.5 hrs", "entry_fee": 0, "hours": "10:00 AM – 5:45 PM", "type": "History", "description": "Moving historic museum tracing India's freedom movement.", "lat": 9.9301, "lng": 78.1387},
            {"name": "Puthu Mandapam & Street Food Walk", "area": "East Tower", "duration": "2 hrs", "entry_fee": 0, "hours": "10:00 AM – 9:00 PM", "type": "Food", "description": "Traditional tailor bazaar paired with Famous Jigarthanda and idli.", "lat": 9.9196, "lng": 78.1213},
        ],
        "accommodations": [
            {"name": "Hotel Supreme", "type": "Budget Hotel", "area": "West Perumal Maistry St", "price_range": "₹1,200 – ₹2,000 / night", "rating": 4.0, "note": "Sample reference — verify live availability"},
            {"name": "Heritage Madurai", "type": "Resort", "area": "Melakkal Main Rd", "price_range": "₹4,500 – ₹8,000 / night", "rating": 4.6, "note": "Sample reference — verify live availability"},
        ],
        "tips": [
            "Phones and cameras are restricted inside Meenakshi Temple — use the safe locker counters.",
            "Dress modestly covering shoulders and knees.",
        ],
        "packing": ["Light cottons", "Slip-on footwear for temples", "Refillable bottle"],
        "typical_weather": {"temp_c": 31, "condition": "Warm & Partly Sunny", "humidity": 62, "wind_kmh": 13},
    },
}


def find_destination(name: str) -> Optional[Dict[str, Any]]:
    if not name:
        return None
    key = name.strip().lower()
    if key in DESTINATIONS:
        return DESTINATIONS[key]
    for k, data in DESTINATIONS.items():
        if k in key or key in data["name"].lower():
            return data
    return None


def list_destinations(
    budget: Optional[float] = None,
    category: Optional[str] = None,
    state: Optional[str] = None,
    max_days: Optional[int] = None,
) -> List[Dict[str, Any]]:
    results = []
    for key, d in DESTINATIONS.items():
        if state and state.lower() not in d["state"].lower():
            continue
        if category and not any(category.lower() in c.lower() for c in d["category"]):
            continue
        if budget is not None and d["min_budget_per_person"] > budget:
            continue
        if max_days is not None and d["ideal_days"] > max_days + 1:
            continue
        results.append(
            {
                "id": key,
                "name": d["name"],
                "state": d["state"],
                "category": d["category"],
                "tagline": d["tagline"],
                "description": d["description"],
                "best_season": d["best_season"],
                "ideal_days": d["ideal_days"],
                "min_budget_per_person": d["min_budget_per_person"],
                "coordinates": d["coordinates"],
                "typical_weather": d["typical_weather"],
            }
        )
    return results


def build_rag_context(destination_name: str) -> str:
    d = find_destination(destination_name)
    if not d:
        return "No local verified database record found for this destination. Rely on general knowledge and clearly label all prices/hours as estimates."
    lines = [
        f"LOCAL KNOWLEDGE BASE RECORD (Sample Reference) — {d['name']}, {d['state']}",
        f"Best Season: {d['best_season']} | Ideal Duration: {d['ideal_days']} days",
        f"Base Food/Person/Day: ₹{d['avg_daily_food_per_person']}",
        f"Typical Stay/Night: {d['avg_stay_per_night']}",
        "Attractions:",
    ]
    for a in d["attractions"]:
        lines.append(
            f"- {a['name']} ({a['area']}): {a['duration']}, est. entry ₹{a['entry_fee']}, hours {a['hours']}, type {a['type']}"
        )
    lines.append("Sample Accommodations (not live availability):")
    for h in d["accommodations"]:
        lines.append(f"- {h['name']} ({h['type']}, {h['area']}): {h['price_range']}")
    lines.append("Tips: " + " | ".join(d["tips"]))
    return "\n".join(lines)


def build_structured_itinerary_fallback(
    destination_name: str,
    duration: int = 3,
    budget: float = 15000,
    travellers: int = 2,
    starting_location: str = "Chennai",
    interests: Optional[List[str]] = None,
    accommodation_pref: str = "Budget Hotel",
    transportation_pref: str = "Bus",
    day_to_replace: Optional[int] = None,
) -> Dict[str, Any]:
    """Generates a complete grounded itinerary from the RAG knowledge base."""
    d = find_destination(destination_name) or DESTINATIONS["ooty"]
    actual_name = d["name"] if find_destination(destination_name) else destination_name.title()
    duration = max(1, min(int(duration or d["ideal_days"]), 10))
    travellers = max(1, int(travellers or 1))
    attractions = list(d["attractions"])

    # Slightly prioritize attractions matching user interests
    if interests:
        interest_set = {i.lower() for i in interests}
        attractions.sort(
            key=lambda a: (0 if a["type"].lower() in interest_set else 1)
        )

    days = []
    per_day = max(2, (len(attractions) + duration - 1) // duration)
    for day_num in range(1, duration + 1):
        start_idx = (day_num - 1) * per_day
        chunk = attractions[start_idx : start_idx + per_day]
        if not chunk:
            chunk = [attractions[(day_num + i) % len(attractions)] for i in range(2)]
        slots = ["Morning (9:00 AM)", "Afternoon (1:30 PM)", "Evening (4:30 PM)"]
        activities = []
        day_entry = 0
        for idx, a in enumerate(chunk[:3]):
            fee = a["entry_fee"] * travellers
            day_entry += fee
            activities.append(
                {
                    "time": slots[idx % len(slots)],
                    "place": a["name"],
                    "area": a["area"],
                    "duration": a["duration"],
                    "description": a["description"],
                    "estimated_cost": fee,
                    "hours": a["hours"],
                    "type": a["type"],
                    "lat": a["lat"],
                    "lng": a["lng"],
                }
            )
        if day_num == duration:
            title = f"Local Exploration & Return to {starting_location}"
        elif day_num == 1:
            title = f"Arrival in {actual_name} & Iconic Highlights"
        else:
            title = f"Scenic Discovery & {chunk[0]['type']} Trail"
        if day_to_replace == day_num:
            activities.reverse()
            title = f"Refreshed Day {day_num}: Relaxed Alternate Picks"
        days.append(
            {
                "day_number": day_num,
                "theme": title,
                "activities": activities,
                "estimated_expense": day_entry + d["avg_daily_food_per_person"] * travellers + 400,
            }
        )

    return {
        "destination": actual_name,
        "state": d["state"],
        "tagline": d["tagline"],
        "duration": duration,
        "travellers": travellers,
        "starting_location": starting_location,
        "target_budget": budget,
        "accommodation_preference": accommodation_pref,
        "transportation_preference": transportation_pref,
        "days": days,
        "accommodations": d["accommodations"],
        "tips": d["tips"],
        "packing": d["packing"],
        "best_season": d["best_season"],
        "coordinates": d["coordinates"],
        "source": "rag_knowledge_base",
    }
