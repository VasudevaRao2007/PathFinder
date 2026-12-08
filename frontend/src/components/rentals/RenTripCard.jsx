import { Car, ExternalLink, MapPin } from "lucide-react";

function MotorcycleIcon({ className = "h-6 w-6" }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      aria-hidden="true"
    >
      <circle cx="5.5" cy="17.5" r="3" />
      <circle cx="18.5" cy="17.5" r="3" />
      <path d="M8.5 17.5h5l3-6h-5.5l-2 3.5" />
      <path d="M14 8h3l2 4.5" />
      <path d="M9.5 11.5h4" />
    </svg>
  );
}

function ScooterIcon({ className = "h-6 w-6" }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      aria-hidden="true"
    >
      <circle cx="6" cy="17.5" r="2.75" />
      <circle cx="18" cy="17.5" r="2.75" />
      <path d="M8.75 17.5H13l1.5-5H17" />
      <path d="M15.5 6.5h2l1 6" />
      <path d="M4.5 13.5c1.5-1.5 4-1.5 5.5 0l1 4" />
    </svg>
  );
}

function BicycleIcon({ className = "h-6 w-6" }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      aria-hidden="true"
    >
      <circle cx="5.5" cy="17" r="3.25" />
      <circle cx="18.5" cy="17" r="3.25" />
      <path d="M12 17V11l-3.5 6M12 11l4.5 6M9 8h3l1.5 3M15.5 7.5h2.5" />
    </svg>
  );
}

const VEHICLE_CATEGORIES = [
  { id: "bikes", label: "Bikes", Icon: MotorcycleIcon },
  { id: "scooters", label: "Scooters", Icon: ScooterIcon },
  { id: "cars", label: "Cars", Icon: Car },
  { id: "bicycles", label: "Bicycles", Icon: BicycleIcon },
];

export default function RenTripCard() {
  return (
    <section
      aria-label="RenTrip external vehicle rental provider"
      className="overflow-hidden rounded-2xl border border-[#123B78]/15 bg-white shadow-sm"
    >
      {/* Top PATH FINDER branded header strip */}
      <div className="bg-gradient-to-r from-[#123B78] via-[#123B78] to-[#0878D1] px-6 py-4 text-white">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            {/* Clean RenTrip official-style monogram badge */}
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-white text-base font-extrabold tracking-tight text-[#123B78] shadow-sm">
              R<span className="text-[#FF7900]">T</span>
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-lg font-extrabold tracking-tight text-white">
                  Ren<span className="text-[#FF7900]">Trip</span>
                </span>
                <span className="rounded-full bg-white/15 px-2.5 py-0.5 text-[11px] font-semibold text-white">
                  External Rental Provider
                </span>
              </div>
              <p className="text-xs text-white/80">Official Website • rentrip.in</p>
            </div>
          </div>

          <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-xs font-medium text-white">
            <MapPin className="h-3.5 w-3.5 text-[#FF7900]" />
            Select pickup location on RenTrip
          </span>
        </div>
      </div>

      {/* Card Body */}
      <div className="p-6">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div className="space-y-4">
            <div>
              <h3 className="text-xl font-bold text-[#123B78]">
                Explore Rental Vehicles with RenTrip
              </h3>
              <p className="mt-1.5 text-sm text-slate-600">
                Find rental bikes, scooters, cars and bicycles at your travel destination.
              </p>
            </div>

            {/* 4 Vehicle Category Icons */}
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
              {VEHICLE_CATEGORIES.map(({ id, label, Icon }) => (
                <div
                  key={id}
                  className="flex items-center gap-2.5 rounded-xl border border-[#0878D1]/20 bg-[#0878D1]/5 px-3.5 py-2.5"
                >
                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-white text-[#0878D1] shadow-xs">
                    <Icon className="h-5 w-5" />
                  </div>
                  <span className="text-sm font-semibold text-[#123B78]">{label}</span>
                </div>
              ))}
            </div>

            <p className="text-xs font-medium text-slate-600">
              Explore available vehicles and rental locations directly on RenTrip.
            </p>
          </div>

          {/* Prominent External Website CTA */}
          <div className="flex shrink-0 flex-col items-stretch gap-2 lg:w-56">
            <a
              href="https://www.rentrip.in/"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#FF7900] px-6 py-3.5 text-sm font-bold text-white shadow-sm transition hover:bg-[#e56d00] focus:outline-none focus:ring-2 focus:ring-[#FF7900] focus:ring-offset-2"
            >
              Explore RenTrip
              <ExternalLink className="h-4 w-4" />
            </a>
            <p className="text-center text-[11px] text-slate-500">
              Opens official RenTrip website in a new tab
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
