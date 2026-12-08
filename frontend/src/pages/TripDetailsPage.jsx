import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import DashboardLayout from "../components/DashboardLayout";
import ErrorBoundary from "../components/ErrorBoundary";
import ErrorMessage from "../components/ErrorMessage";
import Loading from "../components/Loading";
import SavedTripDetails from "../components/SavedTripDetails";
import { travelService } from "../services/travelService";
import { tripService } from "../services/tripService";

export default function TripDetailsPage() {
  const { id } = useParams();
  const [tripData, setTripData] = useState(null);
  const [versions, setVersions] = useState([]);
  const [selectedVersion, setSelectedVersion] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [updating, setUpdating] = useState(false);
  const [updateError, setUpdateError] = useState("");
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  const loadTrip = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [tripRes, verRes] = await Promise.all([
        tripService.getTrip(id),
        tripService.listVersions(id),
      ]);
      if (!mountedRef.current) return;
      setTripData(tripRes);
      setVersions(verRes.versions || []);
      setSelectedVersion(null);
    } catch (err) {
      if (!mountedRef.current) return;
      setError(err?.message || "Could not load travel plan details.");
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    loadTrip();
  }, [loadTrip]);

  const handleSelectVersion = async (versionId) => {
    if (!versionId) {
      setSelectedVersion(null);
      return;
    }
    try {
      const res = await tripService.getVersion(id, versionId);
      if (mountedRef.current) setSelectedVersion(res.version);
    } catch (err) {
      if (mountedRef.current) setUpdateError(err?.message || "Could not load selected version.");
    }
  };

  const handleUpdateTrip = async (payload) => {
    if (updating) return false;
    setUpdating(true);
    setUpdateError("");
    try {
      await tripService.updateTrip(id, payload);
      if (mountedRef.current) await loadTrip();
      return true;
    } catch (err) {
      if (mountedRef.current) setUpdateError(err?.message || "Failed to update trip.");
      return false;
    } finally {
      if (mountedRef.current) setUpdating(false);
    }
  };

  const handleRegenerateTrip = async (preferences) => {
    if (updating) return false;
    setUpdating(true);
    setUpdateError("");
    try {
      const genRes = await travelService.generatePlan({
        ...preferences,
        save_plan: false,
      });
      await tripService.updateTrip(id, {
        title: preferences.trip_title,
        destination_city: genRes.data?.selected_destination || preferences.destination,
        preferences: genRes.data?.preferences || preferences,
        plan: genRes.data,
        change_note: "Regenerated via Coordinator Agent",
      });
      if (mountedRef.current) await loadTrip();
      return true;
    } catch (err) {
      if (mountedRef.current) setUpdateError(err?.message || "Failed to regenerate trip.");
      return false;
    } finally {
      if (mountedRef.current) setUpdating(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-4">
        <Link
          to="/trips"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-navy-900"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Saved Trips
        </Link>

        {loading ? (
          <Loading message="Loading travel plan and historical versions..." />
        ) : error ? (
          <ErrorMessage title="Trip unavailable" message={error} onRetry={loadTrip} />
        ) : (
          <ErrorBoundary title="Unable to render trip details" onRetry={loadTrip}>
            <SavedTripDetails
              tripData={tripData}
              versions={versions}
              selectedVersion={selectedVersion}
              onSelectVersion={handleSelectVersion}
              onUpdateTrip={handleUpdateTrip}
              onRegenerateTrip={handleRegenerateTrip}
              updating={updating}
              updateError={updateError}
            />
          </ErrorBoundary>
        )}
      </div>
    </DashboardLayout>
  );
}
