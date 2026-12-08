import { Link } from "react-router-dom";
import {
  ArrowRight,
  Bot,
  CalendarCheck,
  CloudRain,
  Compass,
  Database,
  Hotel,
  Map,
  Newspaper,
  ShieldCheck,
  Train,
  Wallet,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import BrandLogo from "../components/BrandLogo";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

const FEATURES = [
  {
    icon: Compass,
    title: "Destination Intelligence",
    desc: "Matches destinations to your budget, season, accessibility needs, and travel style.",
  },
  {
    icon: CalendarCheck,
    title: "Day-Wise Itineraries",
    desc: "Spatial ordering prevents backtracking and respects monument closure days.",
  },
  {
    icon: Wallet,
    title: "Transparent Budgeting",
    desc: "Itemizes transport, stays, food, fees, and rentals while separating estimates from verified prices.",
  },
  {
    icon: Train,
    title: "Multimodal Comparison",
    desc: "Compares flights, Indian Railways trains, buses, and road transfers with booking links.",
  },
  {
    icon: CloudRain,
    title: "Climate & News Alerts",
    desc: "Checks live weather forecasts and travel disruption feeds without fabricating alerts.",
  },
  {
    icon: Database,
    title: "Versioned Trip History",
    desc: "Save, edit, duplicate, and audit every version of your personalized travel plan.",
  },
];

const AGENT_STEPS = [
  {
    step: "01",
    title: "Share Preferences",
    desc: "Enter origin, destination (optional), dates, budget, travel type, and interests.",
  },
  {
    step: "02",
    title: "Coordinator Orchestration",
    desc: "The central Coordinator delegates tasks to 12 specialized agents grounded in RAG knowledge.",
  },
  {
    step: "03",
    title: "Conflict & Budget Check",
    desc: "Agents cross-check weather adjustments, check-in alignment, and remaining budget.",
  },
  {
    step: "04",
    title: "Save & Iterate",
    desc: "Persist plans to SQLite3, compare revisions via Plan Versions, and duplicate trips.",
  },
];

const SPECIALIZED_AGENTS = [
  "Coordinator Agent",
  "Destination Agent",
  "Itinerary Agent",
  "Budget Agent",
  "Accommodation Agent",
  "Route Optimization Agent",
  "Route Exploration Agent",
  "Climate Agent",
  "News Impact Agent",
  "Transport Availability Agent",
  "Hotel Details Agent",
  "Vehicle Rental Agent",
  "Event Discovery Agent",
];

export default function Home() {
  const { isAuthenticated } = useAuth();

  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <Navbar />

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-navy-900 text-white">
        <div
          className="absolute inset-0 bg-cover bg-center opacity-30"
          style={{
            backgroundImage:
              "url('https://images.unsplash.com/photo-1524492412937-b28074a5d7da?auto=format&fit=crop&w=1600&q=80')",
          }}
        />
        <div className="absolute inset-0 bg-navy-900/70" />

        <div className="relative mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8 lg:py-24">
          <div className="grid items-center gap-10 lg:grid-cols-12">
            <div className="lg:col-span-8">
              <span className="inline-flex items-center gap-2 rounded-full border border-tealbrand-500/40 bg-tealbrand-600/20 px-3.5 py-1 text-xs font-semibold text-tealbrand-100">
                <Bot className="h-3.5 w-3.5" />
                PATH FINDER • Plan • Explore • Travel Smarter
              </span>
              <h1 className="mt-5 text-4xl font-extrabold tracking-tight text-white sm:text-5xl lg:text-6xl">
                PATH FINDER: Personalized AI Travel Planning
              </h1>
              <p className="mt-5 text-lg leading-relaxed text-slate-200">
                Plan realistic multi-day trips with specialized AI agents for destinations,
                non-overlapping itineraries, budget-constrained cost optimization, hotels,
                intercity transport, weather advisories, and versioned trip history.
              </p>
              <div className="mt-8 flex flex-wrap items-center gap-4">
                <Link
                  to={isAuthenticated ? "/plan-trip" : "/register"}
                  className="inline-flex items-center gap-2 rounded-xl bg-warm-500 px-6 py-3.5 text-sm font-semibold text-white shadow-lg transition hover:bg-warm-600"
                >
                  {isAuthenticated ? "Plan a New Trip" : "Get Started"}
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  to={isAuthenticated ? "/dashboard" : "/login"}
                  className="inline-flex items-center gap-2 rounded-xl border border-white/25 bg-white/10 px-6 py-3.5 text-sm font-semibold text-white backdrop-blur transition hover:bg-white/20"
                >
                  {isAuthenticated ? "Open Dashboard" : "Sign In"}
                </Link>
              </div>
            </div>

            <div className="flex justify-start lg:col-span-4 lg:justify-end">
              <BrandLogo variant="hero" />
            </div>
          </div>
        </div>
      </section>

      {/* Main Features */}
      <section id="features" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="max-w-2xl">
          <p className="text-xs font-bold uppercase tracking-wider text-tealbrand-600">
            Capabilities
          </p>
          <h2 className="mt-2 text-3xl font-bold text-navy-900">
            Everything you need for end-to-end trip planning
          </h2>
          <p className="mt-2 text-slate-600">
            Every section connects directly to the Python backend — zero hardcoded itineraries or
            fabricated prices.
          </p>
        </div>

        <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((f) => {
            const Icon = f.icon;
            return (
              <div key={f.title} className="card-surface p-6 transition hover:shadow-md">
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-navy-50 text-navy-800">
                  <Icon className="h-5 w-5 text-tealbrand-600" />
                </div>
                <h3 className="mt-4 text-lg font-semibold text-navy-900">{f.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">{f.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* How It Works */}
      <section className="border-y border-slate-200 bg-white py-16">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <p className="text-xs font-bold uppercase tracking-wider text-tealbrand-600">
              Workflow
            </p>
            <h2 className="mt-2 text-3xl font-bold text-navy-900">How It Works</h2>
          </div>

          <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {AGENT_STEPS.map((item) => (
              <div key={item.step} className="rounded-2xl border border-slate-200 bg-slate-50 p-6">
                <span className="text-xs font-extrabold tracking-widest text-warm-600">
                  STEP {item.step}
                </span>
                <h3 className="mt-2 text-base font-bold text-navy-900">{item.title}</h3>
                <p className="mt-2 text-sm text-slate-600">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* AI Agent Architecture Overview */}
      <section id="agents" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="grid items-center gap-10 lg:grid-cols-2">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-tealbrand-600">
              Multi-Agent Architecture
            </p>
            <h2 className="mt-2 text-3xl font-bold text-navy-900">
              13 Coordinated Agents Backed by RAG & SQLite3
            </h2>
            <p className="mt-3 text-slate-600">
              Instead of relying on a single monolithic prompt, a central Coordinator Agent
              sequences specialized agents for routes, stays, climate, news impact, events,
              rentals, itinerary pacing, and itemized budgeting.
            </p>

            <div className="mt-6 grid gap-3 sm:grid-cols-2">
              <div className="flex items-start gap-3 rounded-xl border border-slate-200 bg-white p-4">
                <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-tealbrand-600" />
                <div>
                  <p className="text-sm font-semibold text-navy-900">Verified vs Estimated</p>
                  <p className="text-xs text-slate-600">
                    Clear labeling whenever live external APIs are unavailable.
                  </p>
                </div>
              </div>
              <div className="flex items-start gap-3 rounded-xl border border-slate-200 bg-white p-4">
                <Map className="mt-0.5 h-5 w-5 shrink-0 text-tealbrand-600" />
                <div>
                  <p className="text-sm font-semibold text-navy-900">RAG Knowledge Base</p>
                  <p className="text-xs text-slate-600">
                    Grounded in 1,010+ attraction, hotel, and regional guide chunks.
                  </p>
                </div>
              </div>
            </div>
          </div>

          <div className="card-surface p-6">
            <h3 className="text-sm font-bold uppercase tracking-wider text-slate-500">
              Specialized Agent Roster
            </h3>
            <div className="mt-4 flex flex-wrap gap-2">
              {SPECIALIZED_AGENTS.map((agent, idx) => (
                <span
                  key={agent}
                  className={`rounded-xl px-3 py-1.5 text-xs font-semibold ${
                    idx === 0
                      ? "bg-navy-800 text-white"
                      : "border border-slate-200 bg-slate-50 text-navy-800"
                  }`}
                >
                  {agent}
                </span>
              ))}
            </div>
            <div className="mt-6 grid grid-cols-3 gap-3 border-t border-slate-100 pt-5 text-center">
              <div>
                <Hotel className="mx-auto h-5 w-5 text-tealbrand-600" />
                <p className="mt-1 text-xs font-medium text-slate-600">Stays & Details</p>
              </div>
              <div>
                <Newspaper className="mx-auto h-5 w-5 text-tealbrand-600" />
                <p className="mt-1 text-xs font-medium text-slate-600">Live Disruption Check</p>
              </div>
              <div>
                <Wallet className="mx-auto h-5 w-5 text-tealbrand-600" />
                <p className="mt-1 text-xs font-medium text-slate-600">Exact Cost Breakdown</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <Footer />
    </div>
  );
}
