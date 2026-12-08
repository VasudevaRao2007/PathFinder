import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import DashboardLayout from "../components/DashboardLayout";
import Loading from "../components/Loading";
import TravelForm from "../components/TravelForm";
import { useTravel } from "../context/TravelContext";
import { travelService } from "../services/travelService";

export default function PlanTrip() {
  const {
    preferences,
    setPreferences,
    setGeneratedPlan,
    generating,
    setGenerating,
    generationError,
    setGenerationError,
    runPhase2Recommendations,
  } = useTravel();
  const [serverFieldErrors, setServerFieldErrors] = useState({});
  const navigate = useNavigate();
  const submitLockRef = useRef(false);
  const mountedRef = useRef(true);
  const controllerRef = useRef(null);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
      if (controllerRef.current) {
        try {
          controllerRef.current.abort();
        } catch {
          // ignore
        }
      }
    };
  }, []);

  const handleGenerate = async (payload) => {
    if (submitLockRef.current) return;
    submitLockRef.current = true;

    if (controllerRef.current) {
      try {
        controllerRef.current.abort();
      } catch {
        // ignore
      }
    }
    const controller = new AbortController();
    controllerRef.current = controller;

    setGenerating(true);
    setGenerationError("");
    setServerFieldErrors({});
    try {
      const res = await travelService.generateCorePlan(payload, { signal: controller.signal });
      if (!mountedRef.current || controller.signal.aborted) return;

      const corePlan = res?.data;
      if (!corePlan || typeof corePlan !== "object") {
        throw new Error("Backend returned an empty or malformed travel plan response.");
      }

      setGeneratedPlan(corePlan);
      runPhase2Recommendations(corePlan, payload);
      navigate("/travel-results");
    } catch (err) {
      if (!mountedRef.current || controller.signal.aborted) return;
      setGenerationError(err?.message || "Failed to generate travel plan.");
      if (err?.fieldErrors) setServerFieldErrors(err.fieldErrors);
    } finally {
      submitLockRef.current = false;
      if (mountedRef.current) {
        setGenerating(false);
      }
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-tealbrand-600">
            Multi-Agent Trip Builder
          </p>
          <h1 className="mt-1 text-2xl font-bold text-navy-900 sm:text-3xl">
            Plan Your Personalized Journey
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Phase 1 builds your destination, day-wise itinerary, and budget first; Phase 2 optional
            recommendations load concurrently right after.
          </p>
        </div>

        {generating ? (
          <Loading message="Phase 1: Generating destination recommendation, day-wise itinerary, and itemized budget..." />
        ) : (
          <TravelForm
            preferences={preferences}
            setPreferences={setPreferences}
            onSubmit={handleGenerate}
            submitting={generating}
            serverError={generationError}
            serverFieldErrors={serverFieldErrors}
          />
        )}
      </div>
    </DashboardLayout>
  );
}
