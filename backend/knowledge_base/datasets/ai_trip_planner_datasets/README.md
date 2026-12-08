# AI Trip Planner Datasets - India

500 records per category, all 36 states & UTs, as CSV and JSON. Generated 7 Dec 2026 (seed 20261207; rerun `generate_datasets.py` to reproduce).

## Files

| Category | CSV | JSON | Records |
|---|---|---|---|
| buses | csv/buses.csv | json/buses.json | 500 |
| trains | csv/trains.csv | json/trains.json | 500 |
| flights | csv/flights.csv | json/flights.json | 500 |
| hotels | csv/hotels.csv | json/hotels.json | 500 |
| attractions | csv/attractions.csv | json/attractions.json | 500 |

## Important: how realistic is this data?

This is **modelled, not scraped**. Cities, airports (IATA), railway station codes, operators, airlines, hotel brands, aircraft types and the 47 headline trains are real. Distances, durations, fares, ratings, seat counts and schedules are generated from realistic per-km rates and patterns, so they are plausible but are **not live or official**. Specifically:

- Buses: operator names are real brands plus a few plausible regional names; not every operator runs every route. Dates are sample trips between 8 Dec 2026 and 5 Feb 2027.
- Trains: the first 47 rows use real train numbers/names with approximate timings; the rest use generated numbers/names that may coincide with real services. Verify on IRCTC before booking.
- Flights: flight numbers are random within each airline's real range; fares are estimates.
- Hotels: brand + area names are combinations (e.g. 'Lemon Tree Hotel, Banjara Hills'); the property may not exist. Prices are indicative per-night rates in INR.
- Attractions: landmarks are real; coordinates are accurate to roughly 1 km; entry fees are approximate and change. Experiences are generic templates.
- Use for prototyping/training/testing an AI trip planner, not for live booking.

## Conventions

- Currency: INR. Times: 24h local (HH:MM). Dates: ISO 8601.
- CSV: UTF-8 (with BOM for Excel), list fields joined with `|` (e.g. `Free Wi-Fi|Parking`). JSON keeps real arrays, booleans and nulls.
- Empty/null = not applicable (e.g. `fare_SL_inr` on a Rajdhani).

## Schemas

### buses
Scheduled intercity bus trips (private operators, aggregator fleets like Freshbus/Zingbus/IntrCity, and state RTCs) with fares, boarding points and the platforms they're sold on (redBus, AbhiBus, etc.).

| Field | Type | Example |
|---|---|---|
| bus_id | string | BUS00001 |
| operator | string | FlixBus |
| operator_type | string | Aggregator fleet |
| bus_type | string | AC Sleeper (2+1) |
| is_ac | bool | True |
| is_sleeper | bool | True |
| source_city | string | Agartala |
| source_state | string | Tripura |
| boarding_point | string | Old Town |
| destination_city | string | Imphal |
| destination_state | string | Manipur |
| dropping_point | string | City Centre |
| travel_date | string | 2027-01-18 |
| departure_time | string | 19:20 |
| arrival_date | string | 2027-01-19 |
| arrival_time | string | 03:55 |
| duration_hours | float | 8.58 |
| distance_km | int | 363 |
| fare_inr | int | 605 |
| total_seats | int | 30 |
| seats_available | int | 23 |
| rating | float | 4.3 |
| rating_count | int | 255 |
| amenities | list | Blanket & Pillow\|Charging Point\|Emergency Exit\|Free Wi-Fi\|Live Tra |
| booking_platforms | list | FlixBus\|redBus |
| cancellation_policy | string | Non-refundable within 4 hrs of departure |
| operating_days | string | Daily |

### trains
Indian Railways services (Rajdhani, Shatabdi, Vande Bharat, Duronto, Superfast, Express...) with stations, timings, class-wise fares, days of run and punctuality. First 47 rows are real, well-known trains.

| Field | Type | Example |
|---|---|---|
| train_id | string | TRN00001 |
| train_number | string | 12951 |
| train_name | string | Mumbai Rajdhani Express |
| train_type | string | Rajdhani |
| source_city | string | Mumbai |
| source_state | string | Maharashtra |
| source_station_code | string | BCT |
| source_station | string | Mumbai Central |
| destination_city | string | Delhi |
| destination_state | string | Delhi |
| destination_station_code | string | NDLS |
| destination_station | string | New Delhi |
| departure_time | string | 16:35 |
| arrival_time | string | 08:10 |
| arrival_day_offset | int | 1 |
| duration_hours | float | 15.58 |
| distance_km | int | 1297 |
| avg_speed_kmph | int | 83 |
| halts | int | 2 |
| days_of_run | string | Daily |
| classes_available | list | 3A\|2A\|1A |
| class_names | list | AC 3-Tier\|AC 2-Tier\|First AC |
| fare_1A_inr | int | 7190 |
| fare_2A_inr | int | 4400 |
| fare_3A_inr | int | 3090 |
| fare_SL_inr | null | None |
| fare_2S_inr | null | None |
| fare_CC_inr | null | None |
| fare_EC_inr | null | None |
| starting_fare_inr | int | 3090 |
| pantry_car | bool | True |
| tatkal_available | bool | True |
| punctuality_pct | int | 64 |
| avg_delay_min | int | 24 |
| rating | float | 3.5 |
| booking_platforms | list | IRCTC\|Paytm\|redRail\|ixigo Trains |

### flights
Domestic scheduled flights (IndiGo, Air India, Air India Express, Akasa Air, SpiceJet, Alliance Air, Star Air) with airports, terminals, aircraft, fares and baggage.

| Field | Type | Example |
|---|---|---|
| flight_id | string | FLT00001 |
| airline | string | IndiGo |
| airline_code | string | 6E |
| flight_number | string | 6E 5898 |
| aircraft | string | Airbus A320neo |
| cabin_class | string | Economy |
| source_city | string | Ahmedabad |
| source_state | string | Gujarat |
| source_airport_code | string | AMD |
| source_airport | string | Sardar Vallabhbhai Patel International Airport |
| source_terminal | string | T1 |
| destination_city | string | Vijayawada |
| destination_state | string | Andhra Pradesh |
| destination_airport_code | string | VGA |
| destination_airport | string | Vijayawada Airport |
| destination_terminal | string | T1 |
| departure_date | string | 2027-02-05 |
| departure_time | string | 07:05 |
| arrival_date | string | 2027-02-05 |
| arrival_time | string | 09:25 |
| duration_min | int | 140 |
| stops | int | 0 |
| distance_km | int | 1179 |
| base_fare_inr | int | 6585 |
| taxes_fees_inr | int | 1100 |
| total_fare_inr | int | 7685 |
| cabin_baggage_kg | int | 7 |
| checkin_baggage_kg | int | 15 |
| meal_included | bool | False |
| refundable | bool | True |
| seats_left | int | 26 |
| on_time_pct | int | 82 |
| booking_platforms | list | Airline Website\|EaseMyTrip\|Paytm Travel\|MakeMyTrip |

### hotels
Stays from hostels and homestays to luxury chains and heritage hotels (Taj, ITC, Lemon Tree, Treebo, OYO, Zostel...), with prices, amenities and location data.

| Field | Type | Example |
|---|---|---|
| hotel_id | string | HTL00001 |
| name | string | Treebo, Station Road |
| brand | string | Treebo |
| category | string | Budget |
| star_rating | int | 2 |
| city | string | Mussoorie |
| state | string | Uttarakhand |
| area | string | Station Road |
| latitude | float | 30.47199 |
| longitude | float | 78.07269 |
| distance_to_city_center_km | float | 2.5 |
| nearest_airport_code | string | DED |
| distance_to_airport_km | int | 27 |
| nearest_railway_code | string | DDN |
| distance_to_railway_km | int | 23 |
| price_per_night_inr | int | 1600 |
| tax_pct | int | 12 |
| total_price_per_night_inr | int | 1792 |
| room_types | list | Standard Room |
| max_guests_per_room | int | 4 |
| amenities | list | 24x7 Front Desk\|Air Conditioning\|Free Wi-Fi\|Lift\|Power Backup\|Roo |
| breakfast_included | bool | True |
| free_cancellation | bool | False |
| pay_at_hotel | bool | False |
| couple_friendly | bool | True |
| pet_friendly | bool | False |
| check_in_time | string | 14:00 |
| check_out_time | string | 12:00 |
| guest_rating | float | 3.6 |
| review_count | int | 116 |
| booking_platforms | list | Treebo Direct\|Booking.com\|MakeMyTrip\|Goibibo |

### attractions
Tourist landmarks (real places, approximate coordinates) plus bookable-style experiences (heritage walks, food trails, safaris, rafting) across all states/UTs.

| Field | Type | Example |
|---|---|---|
| attraction_id | string | ATR00001 |
| name | string | Red Fort |
| record_type | string | Landmark |
| category | string | Fort |
| city | string | Delhi |
| state | string | Delhi |
| latitude | float | 28.6562 |
| longitude | float | 77.241 |
| entry_fee_inr_indian | int | 35 |
| entry_fee_inr_foreigner | int | 420 |
| opening_time | string | 09:00 |
| closing_time | string | 17:30 |
| closed_on | string | Monday |
| avg_visit_duration_hours | float | 2.5 |
| best_season | string | Oct-Mar |
| rating | float | 4.7 |
| review_count | int | 12542 |
| crowd_level | string | Very High |
| unesco_world_heritage | bool | True |
| family_friendly | bool | True |
| wheelchair_accessible | bool | False |
| photography_allowed | bool | True |
| nearest_airport_code | string | DEL |
| distance_to_airport_km | int | 3 |
| nearest_railway_code | string | NDLS |
| distance_to_railway_km | int | 1 |
| tags | list | fort\|north\|unesco\|R |
| description | string | Red Fort is a well-known fort in Delhi, Delhi (entry from INR 35); a r |
