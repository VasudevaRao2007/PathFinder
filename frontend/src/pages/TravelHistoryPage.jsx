import { useCallback, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { PlusCircle } from "lucide-react";
import ConfirmDeleteTrip from "../components/ConfirmDeleteTrip";
import DashboardLayout from "../components/DashboardLayout";
import ErrorMessage from "../components/ErrorMessage";
import Loading from "../components/Loading";
import SavedTripCard from "../components/SavedTripCard";
import TravelHistory from "../components/TravelHistory";
import { tripService } from "../services/tripService";
import { userService } from "../services/userService";

export default function TravelHistoryPage() {
  const [trips, setTrips] = useState([]);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");
  const [duplicatingId, setDuplicatingId] = useState(null);
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deleting, setDeleting] = useState(false);
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [tripsRes, histRes] = await Promise.all([
        tripService.listTrips(),
        userService.getHistory(50),
      ]);
      if (!mountedRef.current) return;
      setTrips(tripsRes.trips || []);
      setHistory(histRes.history || []);
    } catch (err) {
      if (!mountedRef.current) return;
      setError(err?.message || "Unable to load saved trips.");
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleDuplicate = async (trip) => {
    if (duplicatingId) return;
    setDuplicatingId(trip.trip_id);
    setActionError("");
    try {
      await tripService.duplicateTrip(trip.trip_id);
      if (mountedRef.current) await loadAll();
    } catch (err) {
      if (mountedRef.current) setActionError(err?.message || "Failed to duplicate trip.");
    } finally {
      if (mountedRef.current) setDuplicatingId(null);
    }
  };

  const handleConfirmDelete = async (trip) => {
    if (deleting) return;
    setDeleting(true);
    setActionError("");
    try {
      await tripService.deleteTrip(trip.trip_id);
      if (!mountedRef.current) return;
      setDeleteTarget(null);
      await loadAll();
    } catch (err) {
      if (mountedRef.current) setActionError(err?.message || "Failed to delete trip.");
    } finally {
      if (mountedRef.current) setDeleting(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <h1 className="text-2xl font-bold text-navy-900">Saved Trips & Travel History</h1>
            <p className="mt-1 text-sm text-slate-600">
              View, duplicate, edit, audit historical versions, or remove saved plans.
            </p>
          </div>
          <Link to="/plan-trip" className="btn-primary shrink-0">
            <PlusCircle className="h-4 w-4" />
            New AI Trip
          </Link>
        </div>

        {actionError && <ErrorMessage title="Action failed" message={actionError} />}

        {loading ? (
          <Loading message="Fetching your saved trips and history..." />
        ) : error ? (
          <ErrorMessage title="Could not load trips" message={error} onRetry={loadAll} />
        ) : (
          <>
            {trips.length === 0 ? (
              <div className="card-surface p-8 text-center text-sm text-slate-600">
                No saved travel plans found. Generate a plan and click &ldquo;Save Trip&rdquo; to
                persist it here.
              </div>
            ) : (
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {trips.map((trip) => (
                  <SavedTripCard
                    key={trip.trip_id}
                    trip={trip}
                    onDuplicate={handleDuplicate}
                    onRequestDelete={setDeleteTarget}
                    duplicatingId={duplicatingId}
                  />
                ))}
              </div>
            )}

            <TravelHistory history={history} />
          </>
        )}
      </div>

      <ConfirmDeleteTrip
        trip={deleteTarget}
        deleting={deleting}
        onCancel={() => setDeleteTarget(null)}
        onConfirm={handleConfirmDelete}
      />
    </DashboardLayout>
  );
}
