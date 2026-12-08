-- Normalized SQLite3 Schema for Agentic AI Personalized Travel Planner
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Users (
    user_id TEXT PRIMARY KEY,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',
    home_city TEXT DEFAULT '',
    preferred_currency TEXT NOT NULL DEFAULT 'INR',
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS User_Sessions (
    session_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    csrf_token TEXT NOT NULL,
    ip_address TEXT DEFAULT '',
    user_agent TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    revoked_at TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS User_Preferences (
    preference_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL UNIQUE,
    preferred_travel_style TEXT DEFAULT 'balanced',
    preferred_accommodation TEXT DEFAULT 'standard',
    preferred_transport TEXT DEFAULT 'train',
    dietary_preferences TEXT DEFAULT '',
    accessibility_needs TEXT DEFAULT '',
    interests_json TEXT NOT NULL DEFAULT '[]',
    budget_range_json TEXT NOT NULL DEFAULT '{}',
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Travel_Plans (
    trip_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    starting_location TEXT NOT NULL,
    destination_city TEXT NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    duration_days INTEGER NOT NULL,
    travelers_count INTEGER NOT NULL DEFAULT 1,
    budget_total REAL NOT NULL DEFAULT 0,
    currency TEXT NOT NULL DEFAULT 'INR',
    preferences_json TEXT NOT NULL,
    current_version_id TEXT,
    is_deleted INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Plan_Versions (
    version_id TEXT PRIMARY KEY,
    trip_id TEXT NOT NULL,
    version_number INTEGER NOT NULL,
    change_note TEXT NOT NULL DEFAULT '',
    preferences_json TEXT NOT NULL,
    coordinator_output_json TEXT NOT NULL,
    created_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE (trip_id, version_number),
    FOREIGN KEY (trip_id) REFERENCES Travel_Plans(trip_id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES Users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Travel_History (
    history_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    trip_id TEXT,
    action TEXT NOT NULL,
    summary TEXT NOT NULL,
    metadata_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (trip_id) REFERENCES Travel_Plans(trip_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS Destinations (
    destination_id TEXT PRIMARY KEY,
    trip_id TEXT NOT NULL,
    version_id TEXT NOT NULL,
    city TEXT NOT NULL,
    state TEXT DEFAULT '',
    country TEXT NOT NULL DEFAULT 'India',
    description TEXT NOT NULL DEFAULT '',
    recommendation_reasons_json TEXT NOT NULL DEFAULT '[]',
    attractions_json TEXT NOT NULL DEFAULT '[]',
    estimated_expense REAL DEFAULT 0,
    is_selected INTEGER NOT NULL DEFAULT 0,
    raw_json TEXT NOT NULL DEFAULT '{}',
    FOREIGN KEY (trip_id) REFERENCES Travel_Plans(trip_id) ON DELETE CASCADE,
    FOREIGN KEY (version_id) REFERENCES Plan_Versions(version_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Itinerary_Details (
    itinerary_id TEXT PRIMARY KEY,
    trip_id TEXT NOT NULL,
    version_id TEXT NOT NULL,
    day_number INTEGER NOT NULL,
    trip_date TEXT NOT NULL,
    morning_json TEXT NOT NULL DEFAULT '[]',
    afternoon_json TEXT NOT NULL DEFAULT '[]',
    evening_json TEXT NOT NULL DEFAULT '[]',
    meals_rest_json TEXT NOT NULL DEFAULT '[]',
    accommodation_summary TEXT DEFAULT '',
    daily_estimated_cost REAL DEFAULT 0,
    events_json TEXT NOT NULL DEFAULT '[]',
    raw_json TEXT NOT NULL DEFAULT '{}',
    FOREIGN KEY (trip_id) REFERENCES Travel_Plans(trip_id) ON DELETE CASCADE,
    FOREIGN KEY (version_id) REFERENCES Plan_Versions(version_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Budget_Breakdown (
    budget_id TEXT PRIMARY KEY,
    trip_id TEXT NOT NULL,
    version_id TEXT NOT NULL,
    total_estimated_budget REAL NOT NULL DEFAULT 0,
    cost_per_person REAL NOT NULL DEFAULT 0,
    daily_budget REAL NOT NULL DEFAULT 0,
    remaining_budget REAL NOT NULL DEFAULT 0,
    currency TEXT NOT NULL DEFAULT 'INR',
    categories_json TEXT NOT NULL DEFAULT '{}',
    alternatives_json TEXT NOT NULL DEFAULT '[]',
    price_verification_notes TEXT NOT NULL DEFAULT '',
    raw_json TEXT NOT NULL DEFAULT '{}',
    FOREIGN KEY (trip_id) REFERENCES Travel_Plans(trip_id) ON DELETE CASCADE,
    FOREIGN KEY (version_id) REFERENCES Plan_Versions(version_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Accommodation_Details (
    accommodation_id TEXT PRIMARY KEY,
    trip_id TEXT NOT NULL,
    version_id TEXT NOT NULL,
    hotel_name TEXT NOT NULL,
    category TEXT DEFAULT '',
    address TEXT DEFAULT '',
    rating REAL,
    price_per_night REAL,
    total_price REAL,
    amenities_json TEXT NOT NULL DEFAULT '[]',
    room_info_json TEXT NOT NULL DEFAULT '{}',
    check_in_out_json TEXT NOT NULL DEFAULT '{}',
    distance_info TEXT DEFAULT '',
    booking_url TEXT DEFAULT '',
    is_verified INTEGER NOT NULL DEFAULT 0,
    raw_json TEXT NOT NULL DEFAULT '{}',
    FOREIGN KEY (trip_id) REFERENCES Travel_Plans(trip_id) ON DELETE CASCADE,
    FOREIGN KEY (version_id) REFERENCES Plan_Versions(version_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Transportation_Details (
    transport_id TEXT PRIMARY KEY,
    trip_id TEXT NOT NULL,
    version_id TEXT NOT NULL,
    mode TEXT NOT NULL,
    provider TEXT DEFAULT '',
    departure_location TEXT DEFAULT '',
    arrival_location TEXT DEFAULT '',
    departure_time TEXT DEFAULT '',
    arrival_time TEXT DEFAULT '',
    duration_minutes INTEGER,
    stops INTEGER DEFAULT 0,
    estimated_price REAL,
    availability_status TEXT DEFAULT 'unavailable',
    booking_url TEXT DEFAULT '',
    is_verified INTEGER NOT NULL DEFAULT 0,
    raw_json TEXT NOT NULL DEFAULT '{}',
    FOREIGN KEY (trip_id) REFERENCES Travel_Plans(trip_id) ON DELETE CASCADE,
    FOREIGN KEY (version_id) REFERENCES Plan_Versions(version_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Vehicle_Rentals (
    rental_id TEXT PRIMARY KEY,
    trip_id TEXT NOT NULL,
    version_id TEXT NOT NULL,
    provider TEXT NOT NULL,
    vehicle_type TEXT NOT NULL,
    estimated_cost REAL,
    duration_days INTEGER DEFAULT 1,
    pickup_location TEXT DEFAULT '',
    deposit_info TEXT DEFAULT '',
    availability_status TEXT DEFAULT 'unverified',
    booking_url TEXT DEFAULT '',
    is_verified INTEGER NOT NULL DEFAULT 0,
    raw_json TEXT NOT NULL DEFAULT '{}',
    FOREIGN KEY (trip_id) REFERENCES Travel_Plans(trip_id) ON DELETE CASCADE,
    FOREIGN KEY (version_id) REFERENCES Plan_Versions(version_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Destination_Events (
    event_id TEXT PRIMARY KEY,
    trip_id TEXT NOT NULL,
    version_id TEXT NOT NULL,
    event_name TEXT NOT NULL,
    category TEXT DEFAULT '',
    venue TEXT DEFAULT '',
    event_date TEXT DEFAULT '',
    estimated_price REAL,
    official_url TEXT DEFAULT '',
    is_verified INTEGER NOT NULL DEFAULT 0,
    raw_json TEXT NOT NULL DEFAULT '{}',
    FOREIGN KEY (trip_id) REFERENCES Travel_Plans(trip_id) ON DELETE CASCADE,
    FOREIGN KEY (version_id) REFERENCES Plan_Versions(version_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Travel_Alerts (
    alert_id TEXT PRIMARY KEY,
    trip_id TEXT NOT NULL,
    version_id TEXT NOT NULL,
    alert_type TEXT NOT NULL,
    severity TEXT NOT NULL DEFAULT 'info',
    location TEXT DEFAULT '',
    title TEXT NOT NULL,
    summary TEXT DEFAULT '',
    source_url TEXT DEFAULT '',
    published_at TEXT DEFAULT '',
    recommendations_json TEXT NOT NULL DEFAULT '[]',
    raw_json TEXT NOT NULL DEFAULT '{}',
    FOREIGN KEY (trip_id) REFERENCES Travel_Plans(trip_id) ON DELETE CASCADE,
    FOREIGN KEY (version_id) REFERENCES Plan_Versions(version_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Rental_Search_History (
    search_id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    trip_id TEXT,
    provider TEXT NOT NULL DEFAULT 'RenTrip',
    vehicle_category TEXT NOT NULL DEFAULT 'all',
    destination_city TEXT NOT NULL,
    pickup_location TEXT DEFAULT '',
    pickup_datetime TEXT DEFAULT '',
    return_datetime TEXT DEFAULT '',
    external_booking_url TEXT NOT NULL DEFAULT 'https://www.rentrip.in/',
    booking_reference TEXT DEFAULT '',
    integration_mode TEXT NOT NULL DEFAULT 'external_booking_redirect',
    created_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (trip_id) REFERENCES Travel_Plans(trip_id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_sessions_user ON User_Sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_expires ON User_Sessions(expires_at);
CREATE INDEX IF NOT EXISTS idx_trips_user ON Travel_Plans(user_id, is_deleted);
CREATE INDEX IF NOT EXISTS idx_versions_trip ON Plan_Versions(trip_id, version_number);
CREATE INDEX IF NOT EXISTS idx_history_user ON Travel_History(user_id, created_at);
CREATE INDEX IF NOT EXISTS idx_itinerary_version ON Itinerary_Details(version_id, day_number);
CREATE INDEX IF NOT EXISTS idx_rental_search_user ON Rental_Search_History(user_id, created_at);
