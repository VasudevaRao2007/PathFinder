import { useState } from "react";
import {
  BedDouble,
  Car,
  Check,
  ChevronLeft,
  ChevronRight,
  Compass,
  Heart,
  MapPin,
  Route,
  Sparkles,
  Ticket,
  Train,
  Users,
} from "lucide-react";
import { calculateDurationDays } from "../utils/formatters";
import { validateTravelForm } from "../utils/validators";
import ErrorMessage from "./ErrorMessage";

const TRAVEL_TYPES = [
  { value: "solo", label: "Solo Travel" },
  { value: "couple", label: "Couple Travel" },
  { value: "family", label: "Family Travel" },
  { value: "friends", label: "Friends Trip" },
  { value: "group", label: "Group Tour" },
  { value: "business", label: "Business Travel" },
  { value: "adventure", label: "Adventure Travel" },
  { value: "other", label: "Other" },
];

const INTEREST_OPTIONS = [
  "Adventure",
  "Nature",
  "Historical places",
  "Beaches",
  "Spiritual places",
  "Shopping",
  "Food and local culture",
  "Wildlife",
  "Relaxation",
  "Photography",
  "Entertainment",
  "Festivals and events",
];

const ACCOMMODATION_OPTIONS = [
  { value: "budget", label: "Budget", desc: "Hostels, guesthouses & value stays" },
  { value: "standard", label: "Standard", desc: "Mid-range 3-star & boutique hotels" },
  { value: "premium", label: "Premium", desc: "Luxury, heritage & resort stays" },
  { value: "family", label: "Family-friendly", desc: "Spacious rooms & family amenities" },
  { value: "group", label: "Group accommodation", desc: "Multi-bed rooms & group lodges" },
];

const TRANSPORT_MODES = ["flight", "train", "bus", "car", "taxi"];

const EVENT_OPTIONS = [
  "Concerts",
  "Cultural festivals",
  "Theatre and dance",
  "Fairs and exhibitions",
  "Food festivals",
  "Sports events",
  "Religious celebrations",
  "Night shows",
  "Adventure activities",
  "Seasonal events",
];

const STEPS = [
  { id: 1, title: "Basics & Type", icon: MapPin },
  { id: 2, title: "Interests & Stay", icon: Heart },
  { id: 3, title: "Transport & Route", icon: Train },
  { id: 4, title: "Rentals & Events", icon: Ticket },
];

export default function TravelForm({
  preferences,
  setPreferences,
  onSubmit,
  submitting,
  serverError,
  serverFieldErrors,
}) {
  const [step, setStep] = useState(1);
  const [fieldErrors, setFieldErrors] = useState({});

  const updateField = (name, value) => {
    setPreferences((prev) => ({ ...prev, [name]: value }));
    setFieldErrors((prev) => ({ ...prev, [name]: "" }));
  };

  const toggleMulti = (field, item) => {
    setPreferences((prev) => {
      const list = prev[field] || [];
      const exists = list.includes(item);
      return {
        ...prev,
        [field]: exists ? list.filter((x) => x !== item) : [...list, item],
      };
    });
  };

  const durationDays = calculateDurationDays(preferences.start_date, preferences.end_date);
  const mergedErrors = { ...fieldErrors, ...(serverFieldErrors || {}) };

  const handleNext = () => {
    if (step === 1) {
      const errs = validateTravelForm(preferences);
      const step1Keys = ["starting_location", "start_date", "end_date", "travelers", "budget"];
      const stepErrs = {};
      step1Keys.forEach((k) => {
        if (errs[k]) stepErrs[k] = errs[k];
      });
      if (Object.keys(stepErrs).length > 0) {
        setFieldErrors(stepErrs);
        return;
      }
    }
    setStep((s) => Math.min(4, s + 1));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (submitting) return;

    // Prevent Enter key in steps 1-3 from prematurely submitting the form
    if (step < 4) {
      handleNext();
      return;
    }

    const errs = validateTravelForm(preferences);
    if (Object.keys(errs).length > 0) {
      setFieldErrors(errs);
      if (
        errs.starting_location ||
        errs.start_date ||
        errs.end_date ||
        errs.travelers ||
        errs.budget
      ) {
        setStep(1);
      }
      return;
    }

    const payload = {
      starting_location: preferences.starting_location.trim(),
      destination: preferences.destination.trim(),
      preferred_destination_type: preferences.preferred_destination_type,
      start_date: preferences.start_date,
      end_date: preferences.end_date,
      duration_days: durationDays,
      travelers: Number(preferences.travelers),
      budget: Number(preferences.budget),
      budget_scope: preferences.budget_scope || "group",
      currency: preferences.currency || "INR",
      travel_type: preferences.travel_type,
      interests: [
        ...(preferences.interests || []),
        ...(preferences.event_interests || []),
      ],
      accommodation_category: preferences.accommodation_category,
      transport_ownership: preferences.transport_ownership,
      transport_preferences:
        preferences.transport_ownership === "own"
          ? ["car"]
          : preferences.transport_preferences || [],
      explore_route_stopovers: Boolean(preferences.explore_route_stopovers),
      include_vehicle_rental: Boolean(preferences.include_vehicle_rental),
      vehicle_type_preference: preferences.vehicle_type_preference,
      rental_duration_days: Number(preferences.rental_duration_days || 1),
      rental_vehicles_count: Number(preferences.rental_vehicles_count || 1),
      rental_pickup_location: preferences.rental_pickup_location,
      rental_budget: Number(preferences.rental_budget || 0),
      rental_special_requirements: preferences.rental_special_requirements,
      accessibility_needs: preferences.accessibility_needs,
      dietary_preferences: preferences.dietary_preferences,
      save_plan: Boolean(preferences.save_plan),
      trip_title: preferences.trip_title.trim(),
    };

    onSubmit(payload);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6" noValidate>
      {/* Stepper */}
      <div className="card-surface p-4">
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
          {STEPS.map((s) => {
            const Icon = s.icon;
            const active = step === s.id;
            const completed = step > s.id;
            return (
              <button
                key={s.id}
                type="button"
                onClick={() => setStep(s.id)}
                className={`flex items-center gap-2.5 rounded-xl px-3 py-2.5 text-left text-xs font-semibold transition ${
                  active
                    ? "bg-navy-800 text-white"
                    : completed
                    ? "bg-tealbrand-50 text-tealbrand-700"
                    : "bg-slate-50 text-slate-600 hover:bg-slate-100"
                }`}
              >
                <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-lg bg-white/15">
                  {completed ? <Check className="h-3.5 w-3.5" /> : <Icon className="h-3.5 w-3.5" />}
                </span>
                <span className="truncate">
                  {s.id}. {s.title}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {(serverError || Object.values(fieldErrors).some(Boolean)) && (
        <ErrorMessage
          title={serverError ? "Could not generate travel plan" : "Please check highlighted fields"}
          message={serverError || "Fix the validation errors below before generating your plan."}
          fieldErrors={serverError ? serverFieldErrors : fieldErrors}
        />
      )}

      {/* STEP 1: Section 1 (Basic Info) + Section 2 (Travel Type) */}
      {step === 1 && (
        <div className="space-y-6">
          <div className="card-surface p-6">
            <h2 className="flex items-center gap-2 text-lg font-bold text-navy-900">
              <Compass className="h-5 w-5 text-tealbrand-600" />
              Section 1: Basic Travel Information
            </h2>
            <div className="mt-5 grid gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1.5 block text-sm font-medium text-slate-700">
                  Starting location *
                </label>
                <input
                  type="text"
                  value={preferences.starting_location}
                  onChange={(e) => updateField("starting_location", e.target.value)}
                  placeholder="e.g. Delhi, Mumbai, Bengaluru"
                  className="input-field"
                />
                {mergedErrors.starting_location && (
                  <p className="mt-1 text-xs text-red-600">{mergedErrors.starting_location}</p>
                )}
              </div>

              <div>
                <label className="mb-1.5 block text-sm font-medium text-slate-700">
                  Destination (optional — leave blank for AI pick)
                </label>
                <input
                  type="text"
                  value={preferences.destination}
                  onChange={(e) => updateField("destination", e.target.value)}
                  placeholder="e.g. Jaipur, Goa, Manali"
                  className="input-field"
                />
              </div>

              <div>
                <label className="mb-1.5 block text-sm font-medium text-slate-700">
                  Preferred destination type
                </label>
                <select
                  value={preferences.preferred_destination_type}
                  onChange={(e) => updateField("preferred_destination_type", e.target.value)}
                  className="input-field"
                >
                  <option value="heritage">Heritage & Culture</option>
                  <option value="hills">Hills & Mountains</option>
                  <option value="beach">Beaches & Coastal</option>
                  <option value="spiritual">Spiritual & Pilgrimage</option>
                  <option value="wildlife">Wildlife & Nature</option>
                  <option value="city">Metropolitan & Urban</option>
                </select>
              </div>

              <div>
                <label className="mb-1.5 block text-sm font-medium text-slate-700">
                  Number of travelers *
                </label>
                <input
                  type="number"
                  min={1}
                  max={30}
                  value={preferences.travelers}
                  onChange={(e) => updateField("travelers", e.target.value)}
                  className="input-field"
                />
                {mergedErrors.travelers && (
                  <p className="mt-1 text-xs text-red-600">{mergedErrors.travelers}</p>
                )}
              </div>

              <div>
                <label className="mb-1.5 block text-sm font-medium text-slate-700">
                  Start date *
                </label>
                <input
                  type="date"
                  value={preferences.start_date}
                  onChange={(e) => updateField("start_date", e.target.value)}
                  className="input-field"
                />
                {mergedErrors.start_date && (
                  <p className="mt-1 text-xs text-red-600">{mergedErrors.start_date}</p>
                )}
              </div>

              <div>
                <label className="mb-1.5 block text-sm font-medium text-slate-700">
                  End date *
                </label>
                <input
                  type="date"
                  value={preferences.end_date}
                  min={preferences.start_date || undefined}
                  onChange={(e) => updateField("end_date", e.target.value)}
                  className="input-field"
                />
                {mergedErrors.end_date && (
                  <p className="mt-1 text-xs text-red-600">{mergedErrors.end_date}</p>
                )}
              </div>

              <div>
                <label className="mb-1.5 block text-sm font-medium text-slate-700">
                  Total budget (INR) *
                </label>
                <input
                  type="number"
                  min={500}
                  step={500}
                  value={preferences.budget}
                  onChange={(e) => updateField("budget", e.target.value)}
                  className="input-field"
                />
                {mergedErrors.budget && (
                  <p className="mt-1 text-xs text-red-600">{mergedErrors.budget}</p>
                )}
              </div>

              <div>
                <label className="mb-1.5 block text-sm font-medium text-slate-700">
                  Budget applies to
                </label>
                <select
                  value={preferences.budget_scope || "group"}
                  onChange={(e) => updateField("budget_scope", e.target.value)}
                  className="input-field"
                >
                  <option value="group">Entire Group Combined (Default)</option>
                  <option value="per_person">Per Person</option>
                </select>
                <p className="mt-1 text-[11px] text-slate-500">
                  Effective group limit: INR{" "}
                  {(
                    (preferences.budget_scope === "per_person"
                      ? Number(preferences.budget || 0) * Math.max(1, Number(preferences.travelers || 1))
                      : Number(preferences.budget || 0)) || 0
                  ).toLocaleString("en-IN")}
                </p>
              </div>

              <div className="sm:col-span-2">
                <div className="w-full rounded-xl bg-navy-50 px-4 py-2.5 text-sm font-medium text-navy-800">
                  Duration:{" "}
                  <strong>
                    {preferences.start_date && preferences.end_date
                      ? `${durationDays} day(s)`
                      : "Select dates"}
                  </strong>
                </div>
              </div>
            </div>
          </div>

          <div className="card-surface p-6">
            <h2 className="flex items-center gap-2 text-lg font-bold text-navy-900">
              <Users className="h-5 w-5 text-tealbrand-600" />
              Section 2: Travel Type
            </h2>
            <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
              {TRAVEL_TYPES.map((t) => {
                const selected = preferences.travel_type === t.value;
                return (
                  <button
                    key={t.value}
                    type="button"
                    onClick={() => updateField("travel_type", t.value)}
                    className={`rounded-xl border px-3.5 py-3 text-left text-sm font-semibold transition ${
                      selected
                        ? "border-tealbrand-600 bg-tealbrand-50 text-tealbrand-700"
                        : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                    }`}
                  >
                    {t.label}
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* STEP 2: Section 3 (Interests) + Section 4 (Accommodation) */}
      {step === 2 && (
        <div className="space-y-6">
          <div className="card-surface p-6">
            <h2 className="flex items-center gap-2 text-lg font-bold text-navy-900">
              <Heart className="h-5 w-5 text-tealbrand-600" />
              Section 3: Travel Interests
            </h2>
            <p className="mt-1 text-xs text-slate-500">Select all interests you want prioritized.</p>
            <div className="mt-4 flex flex-wrap gap-2.5">
              {INTEREST_OPTIONS.map((item) => {
                const active = (preferences.interests || []).includes(item);
                return (
                  <button
                    key={item}
                    type="button"
                    onClick={() => toggleMulti("interests", item)}
                    className={`rounded-full border px-4 py-2 text-xs font-semibold transition ${
                      active
                        ? "border-navy-800 bg-navy-800 text-white"
                        : "border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
                    }`}
                  >
                    {item}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="card-surface p-6">
            <h2 className="flex items-center gap-2 text-lg font-bold text-navy-900">
              <BedDouble className="h-5 w-5 text-tealbrand-600" />
              Section 4: Accommodation Tier
            </h2>
            <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {ACCOMMODATION_OPTIONS.map((opt) => {
                const selected = preferences.accommodation_category === opt.value;
                return (
                  <button
                    key={opt.value}
                    type="button"
                    onClick={() => updateField("accommodation_category", opt.value)}
                    className={`rounded-xl border p-4 text-left transition ${
                      selected
                        ? "border-tealbrand-600 bg-tealbrand-50"
                        : "border-slate-200 bg-white hover:bg-slate-50"
                    }`}
                  >
                    <p className="text-sm font-bold text-navy-900">{opt.label}</p>
                    <p className="mt-1 text-xs text-slate-600">{opt.desc}</p>
                  </button>
                );
              })}
            </div>

            <div className="mt-5 grid gap-4 sm:grid-cols-2">
              <div>
                <label className="mb-1.5 block text-sm font-medium text-slate-700">
                  Dietary preferences (optional)
                </label>
                <input
                  type="text"
                  value={preferences.dietary_preferences}
                  onChange={(e) => updateField("dietary_preferences", e.target.value)}
                  placeholder="e.g. Vegetarian, Jain, Vegan"
                  className="input-field"
                />
              </div>
              <div>
                <label className="mb-1.5 block text-sm font-medium text-slate-700">
                  Accessibility needs (optional)
                </label>
                <input
                  type="text"
                  value={preferences.accessibility_needs}
                  onChange={(e) => updateField("accessibility_needs", e.target.value)}
                  placeholder="e.g. Wheelchair access, ground-floor room"
                  className="input-field"
                />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* STEP 3: Section 5 (Transportation) + Section 6 (Route Exploration) */}
      {step === 3 && (
        <div className="space-y-6">
          <div className="card-surface p-6">
            <h2 className="flex items-center gap-2 text-lg font-bold text-navy-900">
              <Train className="h-5 w-5 text-tealbrand-600" />
              Section 5: Transportation Preferences
            </h2>
            <div className="mt-4 grid gap-3 sm:grid-cols-3">
              {[
                { value: "own", label: "I have my own transportation" },
                { value: "recommendations", label: "I want AI recommendations" },
                { value: "unsure", label: "Not sure — compare all options" },
              ].map((opt) => (
                <button
                  key={opt.value}
                  type="button"
                  onClick={() => updateField("transport_ownership", opt.value)}
                  className={`rounded-xl border p-4 text-left text-sm font-semibold transition ${
                    preferences.transport_ownership === opt.value
                      ? "border-tealbrand-600 bg-tealbrand-50 text-tealbrand-700"
                      : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                  }`}
                >
                  {opt.label}
                </button>
              ))}
            </div>

            {preferences.transport_ownership !== "own" && (
              <div className="mt-5">
                <p className="mb-2 text-xs font-semibold uppercase text-slate-500">
                  Preferred transport modes
                </p>
                <div className="flex flex-wrap gap-2">
                  {TRANSPORT_MODES.map((mode) => {
                    const active = (preferences.transport_preferences || []).includes(mode);
                    return (
                      <button
                        key={mode}
                        type="button"
                        onClick={() => toggleMulti("transport_preferences", mode)}
                        className={`rounded-xl border px-4 py-2 text-xs font-semibold capitalize transition ${
                          active
                            ? "border-navy-800 bg-navy-800 text-white"
                            : "border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
                        }`}
                      >
                        {mode}
                      </button>
                    );
                  })}
                </div>
              </div>
            )}
          </div>

          <div className="card-surface p-6">
            <h2 className="flex items-center gap-2 text-lg font-bold text-navy-900">
              <Route className="h-5 w-5 text-tealbrand-600" />
              Section 6: Route Exploration & Stopovers
            </h2>
            <p className="mt-1 text-sm text-slate-600">
              Would you like our Route Exploration Agent to suggest scenic and historical stopovers
              along the journey?
            </p>
            <div className="mt-4 flex gap-3">
              {[
                { val: true, label: "Yes, suggest optional stopovers" },
                { val: false, label: "No, direct route only" },
              ].map((opt) => (
                <button
                  key={String(opt.val)}
                  type="button"
                  onClick={() => updateField("explore_route_stopovers", opt.val)}
                  className={`rounded-xl border px-4 py-2.5 text-sm font-semibold transition ${
                    preferences.explore_route_stopovers === opt.val
                      ? "border-tealbrand-600 bg-tealbrand-50 text-tealbrand-700"
                      : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                  }`}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* STEP 4: Section 7 (Vehicle Rental) + Section 8 (Events & Save Option) */}
      {step === 4 && (
        <div className="space-y-6">
          <div className="card-surface p-6">
            <h2 className="flex items-center gap-2 text-lg font-bold text-navy-900">
              <Car className="h-5 w-5 text-tealbrand-600" />
              Section 7: Destination Vehicle Rental
            </h2>
            <p className="mt-1 text-sm text-slate-600">
              Do you need a rental scooter, bike, car, SUV, bicycle, or EV at the destination?
            </p>
            <div className="mt-4 flex gap-3">
              {[
                { val: true, label: "Yes, include vehicle rental" },
                { val: false, label: "No rental needed" },
              ].map((opt) => (
                <button
                  key={String(opt.val)}
                  type="button"
                  onClick={() => updateField("include_vehicle_rental", opt.val)}
                  className={`rounded-xl border px-4 py-2.5 text-sm font-semibold transition ${
                    preferences.include_vehicle_rental === opt.val
                      ? "border-tealbrand-600 bg-tealbrand-50 text-tealbrand-700"
                      : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                  }`}
                >
                  {opt.label}
                </button>
              ))}
            </div>

            {preferences.include_vehicle_rental && (
              <div className="mt-5 grid gap-4 border-t border-slate-100 pt-5 sm:grid-cols-2 lg:grid-cols-3">
                <div>
                  <label className="mb-1.5 block text-xs font-semibold text-slate-700">
                    Vehicle type
                  </label>
                  <select
                    value={preferences.vehicle_type_preference}
                    onChange={(e) => updateField("vehicle_type_preference", e.target.value)}
                    className="input-field"
                  >
                    <option value="scooter">Scooter</option>
                    <option value="bike">Bike</option>
                    <option value="motorcycle">Motorcycle</option>
                    <option value="car">Car (Self-Drive)</option>
                    <option value="suv">SUV</option>
                    <option value="bicycle">Bicycle</option>
                    <option value="electric_vehicle">Electric Vehicle</option>
                  </select>
                </div>
                <div>
                  <label className="mb-1.5 block text-xs font-semibold text-slate-700">
                    Rental duration (days)
                  </label>
                  <input
                    type="number"
                    min={1}
                    max={60}
                    value={preferences.rental_duration_days}
                    onChange={(e) => updateField("rental_duration_days", e.target.value)}
                    className="input-field"
                  />
                  {mergedErrors.rental_duration_days && (
                    <p className="mt-1 text-xs text-red-600">{mergedErrors.rental_duration_days}</p>
                  )}
                </div>
                <div>
                  <label className="mb-1.5 block text-xs font-semibold text-slate-700">
                    Number of vehicles
                  </label>
                  <input
                    type="number"
                    min={1}
                    max={10}
                    value={preferences.rental_vehicles_count}
                    onChange={(e) => updateField("rental_vehicles_count", e.target.value)}
                    className="input-field"
                  />
                </div>
                <div>
                  <label className="mb-1.5 block text-xs font-semibold text-slate-700">
                    Pickup location
                  </label>
                  <input
                    type="text"
                    value={preferences.rental_pickup_location}
                    onChange={(e) => updateField("rental_pickup_location", e.target.value)}
                    placeholder="Airport, Railway Station, Hotel..."
                    className="input-field"
                  />
                </div>
                <div>
                  <label className="mb-1.5 block text-xs font-semibold text-slate-700">
                    Rental budget (INR)
                  </label>
                  <input
                    type="number"
                    min={0}
                    value={preferences.rental_budget}
                    onChange={(e) => updateField("rental_budget", e.target.value)}
                    className="input-field"
                  />
                </div>
                <div>
                  <label className="mb-1.5 block text-xs font-semibold text-slate-700">
                    Special requirements
                  </label>
                  <input
                    type="text"
                    value={preferences.rental_special_requirements}
                    onChange={(e) => updateField("rental_special_requirements", e.target.value)}
                    placeholder="Helmet, child seat, automatic..."
                    className="input-field"
                  />
                </div>
              </div>
            )}
          </div>

          <div className="card-surface p-6">
            <h2 className="flex items-center gap-2 text-lg font-bold text-navy-900">
              <Ticket className="h-5 w-5 text-tealbrand-600" />
              Section 8: Events, Shows & Save Options
            </h2>
            <p className="mt-1 text-xs text-slate-500">
              Select events to search within your travel dates.
            </p>
            <div className="mt-4 flex flex-wrap gap-2">
              {EVENT_OPTIONS.map((ev) => {
                const active = (preferences.event_interests || []).includes(ev);
                return (
                  <button
                    key={ev}
                    type="button"
                    onClick={() => toggleMulti("event_interests", ev)}
                    className={`rounded-full border px-3.5 py-1.5 text-xs font-semibold transition ${
                      active
                        ? "border-tealbrand-600 bg-tealbrand-600 text-white"
                        : "border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
                    }`}
                  >
                    {ev}
                  </button>
                );
              })}
            </div>

            <div className="mt-6 grid gap-4 border-t border-slate-100 pt-5 sm:grid-cols-2">
              <label className="flex cursor-pointer items-center gap-3 rounded-xl border border-slate-200 bg-slate-50 p-3.5">
                <input
                  type="checkbox"
                  checked={Boolean(preferences.save_plan)}
                  onChange={(e) => updateField("save_plan", e.target.checked)}
                  className="h-4 w-4 rounded border-slate-300 text-tealbrand-600 focus:ring-tealbrand-500"
                />
                <span className="text-sm font-medium text-navy-900">
                  Automatically save generated plan to My Trips
                </span>
              </label>

              <div>
                <input
                  type="text"
                  value={preferences.trip_title}
                  onChange={(e) => updateField("trip_title", e.target.value)}
                  placeholder="Optional trip title (e.g. Rajasthan Winter Escape)"
                  className="input-field"
                />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Navigation & Submit Footer */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={() => setStep((s) => Math.max(1, s - 1))}
          disabled={step === 1 || submitting}
          className="btn-outline"
        >
          <ChevronLeft className="h-4 w-4" />
          Previous
        </button>

        {step < 4 ? (
          <button type="button" onClick={handleNext} className="btn-primary">
            Next Section
            <ChevronRight className="h-4 w-4" />
          </button>
        ) : (
          <button type="submit" disabled={submitting} className="btn-secondary px-7 py-3">
            <Sparkles className="h-4 w-4" />
            {submitting ? "Coordinating 13 AI Agents..." : "Generate Personalized Travel Plan"}
          </button>
        )}
      </div>
    </form>
  );
}
