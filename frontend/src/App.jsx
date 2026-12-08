import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import ErrorBoundary from "./components/ErrorBoundary";
import ProtectedRoute from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContext";
import { TravelProvider } from "./context/TravelContext";
import Dashboard from "./pages/Dashboard";
import Home from "./pages/Home";
import LoginPage from "./pages/LoginPage";
import PlanTrip from "./pages/PlanTrip";
import ProfilePage from "./pages/ProfilePage";
import RegisterPage from "./pages/RegisterPage";
import TravelHistoryPage from "./pages/TravelHistoryPage";
import TravelResults from "./pages/TravelResults";
import TripDetailsPage from "./pages/TripDetailsPage";

export default function App() {
  return (
    <ErrorBoundary
      title="Application error"
      fallbackAction={
        <a href="/" className="btn-outline text-xs">
          Return Home
        </a>
      }
    >
      <AuthProvider>
        <TravelProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />

              <Route
                path="/dashboard"
                element={
                  <ProtectedRoute>
                    <Dashboard />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/plan-trip"
                element={
                  <ProtectedRoute>
                    <PlanTrip />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/travel-results"
                element={
                  <ProtectedRoute>
                    <TravelResults />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/trips"
                element={
                  <ProtectedRoute>
                    <TravelHistoryPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/trips/:id"
                element={
                  <ProtectedRoute>
                    <TripDetailsPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/profile"
                element={
                  <ProtectedRoute>
                    <ProfilePage />
                  </ProtectedRoute>
                }
              />

              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </TravelProvider>
      </AuthProvider>
    </ErrorBoundary>
  );
}
