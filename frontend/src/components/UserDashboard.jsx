import { Link } from "react-router-dom";
import {
  ArrowRight,
  Briefcase,
  Calendar,
  Clock,
  History,
  MapPin,
  PlusCircle,
  Sparkles,
  UserCircle,
} from "lucide-react";
import { formatCurrency, formatDate, formatDateTime } from "../utils/formatters";

export default function UserDashboard({ user, profile, trips, history, backendHealth }) {
  const today = new Date().toISOString().slice(0, 10);
  const upcomingTrips = trips.filter((t) => t.start_date >= today);
  const recentTrips = trips.slice(0, 4);
  const recentHistory = history.slice(0, 5);

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div className="flex flex-col justify-between gap-4 rounded-2xl bg-navy-900 p-6 text-white shadow-sm sm:flex-row sm:items-center">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-tealbrand-100">
            Travel Command Center
          </p>
          <h1 className="mt-1 text-2xl font-bold sm:text-3xl">
            Welcome back, {user?.full_name || "Traveler"}
          </h1>
          <p className="mt-1 text-sm text-slate-300">
            {user?.home_city
              ? `Home base: ${user.home_city} • Preferred currency: ${user.preferred_currency || "INR"}`
              : "Configure your home city and travel style in Profile, or start a new AI trip plan."}
          </p>
        </div>
        <Link
          to="/plan-trip"
          className="inline-flex shrink-0 items-center gap-2 rounded-xl bg-warm-500 px-5 py-3 text-sm font-semibold text-white shadow transition hover:bg-warm-600"
        >
          <PlusCircle className="h-4 w-4" />
          Create New Trip
        </Link>
      </div>

      {/* Backend AI & RAG Status Strip */}
      {backendHealth && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white px-4 py-3 text-xs text-slate-600">
          <div className="flex flex-wrap items-center gap-4">
            <span className="inline-flex items-center gap-1.5 font-semibold text-emerald-700">
              <span className="h-2 w-2 rounded-full bg-emerald-500" />
              Backend Connected
            </span>
            <span>
              Groq LLM:{" "}
              <strong className={backendHealth.groq_configured ? "text-emerald-700" : "text-amber-700"}>
                {backendHealth.groq_configured ? "Configured" : "Unconfigured (Dataset/RAG mode)"}
              </strong>
            </span>
            <span>
              Vector Store: <strong>{backendHealth.vector_store?.backend || "active"}</strong> (
              {backendHealth.faiss_chunks_indexed || 0} chunks)
            </span>
          </div>
          <span className="text-slate-400">
            Embeddings: {backendHealth.embeddings?.backend}
          </span>
        </div>
      )}

      {/* Summary KPIs */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="card-surface p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase text-slate-500">Total Saved Trips</span>
            <Briefcase className="h-4 w-4 text-tealbrand-600" />
          </div>
          <p className="mt-2 text-3xl font-bold text-navy-900">{trips.length}</p>
          <Link to="/trips" className="mt-2 inline-flex items-center gap-1 text-xs font-semibold text-tealbrand-600 hover:underline">
            View all trips <ArrowRight className="h-3 w-3" />
          </Link>
        </div>

        <div className="card-surface p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase text-slate-500">Upcoming Trips</span>
            <Calendar className="h-4 w-4 text-warm-500" />
          </div>
          <p className="mt-2 text-3xl font-bold text-navy-900">{upcomingTrips.length}</p>
          <p className="mt-2 text-xs text-slate-500">
            {upcomingTrips[0]
              ? `Next: ${upcomingTrips[0].destination_city} (${formatDate(upcomingTrips[0].start_date)})`
              : "No upcoming departures scheduled"}
          </p>
        </div>

        <div className="card-surface p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase text-slate-500">Activity Events</span>
            <History className="h-4 w-4 text-navy-700" />
          </div>
          <p className="mt-2 text-3xl font-bold text-navy-900">{history.length}</p>
          <Link to="/trips#history" className="mt-2 inline-flex items-center gap-1 text-xs font-semibold text-tealbrand-600 hover:underline">
            Inspect history <ArrowRight className="h-3 w-3" />
          </Link>
        </div>

        <div className="card-surface p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase text-slate-500">Saved Style</span>
            <UserCircle className="h-4 w-4 text-tealbrand-600" />
          </div>
          <p className="mt-2 text-lg font-bold capitalize text-navy-900">
            {profile?.preferences?.preferred_travel_style || "Balanced"}
          </p>
          <Link to="/profile" className="mt-3 inline-flex items-center gap-1 text-xs font-semibold text-tealbrand-600 hover:underline">
            Edit profile <ArrowRight className="h-3 w-3" />
          </Link>
        </div>
      </div>

      {/* Main Content Split: Recent Trips + Activity History */}
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="card-surface p-6 lg:col-span-2">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-navy-900">Recent Saved Travel Plans</h2>
            <Link to="/trips" className="text-xs font-semibold text-tealbrand-600 hover:underline">
              Manage All
            </Link>
          </div>

          {recentTrips.length === 0 ? (
            <div className="mt-6 rounded-xl border border-dashed border-slate-300 bg-slate-50 p-8 text-center">
              <Sparkles className="mx-auto h-8 w-8 text-tealbrand-600" />
              <p className="mt-2 text-sm font-semibold text-navy-900">No saved trips yet</p>
              <p className="mt-1 text-xs text-slate-600">
                Launch the AI multi-agent planner to generate and save your first itinerary.
              </p>
              <Link to="/plan-trip" className="btn-secondary mt-4">
                Plan Your First Trip
              </Link>
            </div>
          ) : (
            <div className="mt-4 divide-y divide-slate-100">
              {recentTrips.map((trip) => (
                <div key={trip.trip_id} className="flex flex-col justify-between gap-3 py-4 sm:flex-row sm:items-center">
                  <div>
                    <Link
                      to={`/trips/${trip.trip_id}`}
                      className="text-sm font-bold text-navy-900 hover:text-tealbrand-600"
                    >
                      {trip.title}
                    </Link>
                    <div className="mt-1 flex flex-wrap items-center gap-3 text-xs text-slate-500">
                      <span className="inline-flex items-center gap-1">
                        <MapPin className="h-3.5 w-3.5 text-tealbrand-600" />
                        {trip.starting_location} → {trip.destination_city}
                      </span>
                      <span>
                        {formatDate(trip.start_date)} – {formatDate(trip.end_date)} ({trip.duration_days}d)
                      </span>
                      <span>{formatCurrency(trip.budget_total, trip.currency)}</span>
                    </div>
                  </div>
                  <Link to={`/trips/${trip.trip_id}`} className="btn-outline py-1.5 text-xs">
                    Open Plan
                  </Link>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card-surface p-6">
          <h2 className="text-lg font-bold text-navy-900">Recent Activity</h2>
          {recentHistory.length === 0 ? (
            <p className="mt-4 text-sm text-slate-500">No recorded planning actions yet.</p>
          ) : (
            <ul className="mt-4 space-y-3">
              {recentHistory.map((item) => (
                <li key={item.history_id} className="rounded-xl border border-slate-100 bg-slate-50 p-3">
                  <p className="text-xs font-semibold text-navy-900">{item.summary}</p>
                  <p className="mt-1 flex items-center gap-1 text-[11px] text-slate-500">
                    <Clock className="h-3 w-3" />
                    {formatDateTime(item.created_at)}
                  </p>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}
