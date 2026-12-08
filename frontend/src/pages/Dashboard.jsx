import { useCallback, useEffect, useRef, useState } from "react";
import DashboardLayout from "../components/DashboardLayout";
import ErrorMessage from "../components/ErrorMessage";
import Loading from "../components/Loading";
import UserDashboard from "../components/UserDashboard";
import { useAuth } from "../hooks/useAuth";
import { authService } from "../services/authService";
import { tripService } from "../services/tripService";
import { userService } from "../services/userService";

export default function Dashboard() {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [trips, setTrips] = useState([]);
  const [history, setHistory] = useState([]);
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [profRes, tripsRes, histRes, healthRes] = await Promise.all([
        userService.getProfile(),
        tripService.listTrips(),
        userService.getHistory(25),
        authService.checkHealth().catch(() => null),
      ]);
      if (!mountedRef.current) return;
      setProfile(profRes);
      setTrips(tripsRes.trips || []);
      setHistory(histRes.history || []);
      setHealth(healthRes);
    } catch (err) {
      if (!mountedRef.current) return;
      setError(err?.message || "Failed to load dashboard data from backend.");
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  return (
    <DashboardLayout>
      {loading ? (
        <Loading message="Loading your dashboard and saved trips..." />
      ) : error ? (
        <ErrorMessage title="Dashboard unavailable" message={error} onRetry={loadDashboard} />
      ) : (
        <UserDashboard
          user={user}
          profile={profile}
          trips={trips}
          history={history}
          backendHealth={health}
        />
      )}
    </DashboardLayout>
  );
}
