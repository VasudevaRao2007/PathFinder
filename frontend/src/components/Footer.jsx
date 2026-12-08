import { Link } from "react-router-dom";
import BrandLogo from "./BrandLogo";

export default function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-navy-900 text-slate-300">
      <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="grid gap-8 md:grid-cols-3">
          <div>
            <BrandLogo variant="footer" />
            <p className="mt-3 text-sm leading-relaxed text-slate-400">
              <strong className="text-white">PATH FINDER</strong> — Plan • Explore • Travel Smarter.
              Agentic AI Personalized Travel Planning Platform powered by a 13-agent Python
              orchestrator, Groq Cloud reasoning, FAISS vector search, and SQLite3 persistence.
            </p>
          </div>
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Platform
            </h3>
            <ul className="mt-3 space-y-2 text-sm">
              <li>
                <Link to="/plan-trip" className="hover:text-white">
                  AI Trip Planner
                </Link>
              </li>
              <li>
                <Link to="/dashboard" className="hover:text-white">
                  Dashboard
                </Link>
              </li>
              <li>
                <Link to="/trips" className="hover:text-white">
                  Saved Trips & Versions
                </Link>
              </li>
              <li>
                <Link to="/profile" className="hover:text-white">
                  Travel Preferences
                </Link>
              </li>
            </ul>
          </div>
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
              Data Transparency
            </h3>
            <p className="mt-3 text-xs leading-relaxed text-slate-400">
              Live weather, news, events, and transport availability are fetched from configured
              APIs. Modelled benchmark estimates are clearly labeled separately from verified
              live data.
            </p>
          </div>
        </div>
        <div className="mt-8 border-t border-slate-800 pt-6 text-xs text-slate-500">
          © {new Date().getFullYear()} PATH FINDER — Plan • Explore • Travel Smarter.
        </div>
      </div>
    </footer>
  );
}
