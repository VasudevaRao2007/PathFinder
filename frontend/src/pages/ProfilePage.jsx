import { useCallback, useEffect, useRef, useState } from "react";
import DashboardLayout from "../components/DashboardLayout";
import ErrorMessage from "../components/ErrorMessage";
import Loading from "../components/Loading";
import UserProfile from "../components/UserProfile";
import { useAuth } from "../hooks/useAuth";
import { userService } from "../services/userService";

export default function ProfilePage() {
  const { setUser } = useAuth();
  const [profileData, setProfileData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState("");
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  const loadProfile = useCallback(async () => {
    setLoading(true);
    setLoadError("");
    try {
      const res = await userService.getProfile();
      if (!mountedRef.current) return;
      setProfileData(res);
    } catch (err) {
      if (!mountedRef.current) return;
      setLoadError(err?.message || "Failed to load profile.");
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadProfile();
  }, [loadProfile]);

  const handleSave = async (payload) => {
    if (saving) return false;
    setSaving(true);
    setSaveError("");
    try {
      const updated = await userService.updateProfile(payload);
      if (!mountedRef.current) return false;
      setProfileData(updated);
      if (updated.user) setUser((prev) => ({ ...prev, ...updated.user }));
      return true;
    } catch (err) {
      if (mountedRef.current) setSaveError(err?.message || "Failed to update profile.");
      return false;
    } finally {
      if (mountedRef.current) setSaving(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">User Profile & Preferences</h1>
          <p className="mt-1 text-sm text-slate-600">
            Manage your account information and default travel planning preferences.
          </p>
        </div>

        {loading ? (
          <Loading message="Loading user profile..." />
        ) : loadError ? (
          <ErrorMessage title="Profile unavailable" message={loadError} onRetry={loadProfile} />
        ) : (
          <UserProfile
            profileData={profileData}
            onSave={handleSave}
            saving={saving}
            error={saveError}
          />
        )}
      </div>
    </DashboardLayout>
  );
}
