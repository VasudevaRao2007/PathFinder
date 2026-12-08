import pathFinderLogo from "../assets/path-finder-logo.jpg";

/**
 * Displays the official PATH FINDER logo using the original unmodified asset.
 */
export default function BrandLogo({ variant = "navbar", className = "" }) {
  if (variant === "hero") {
    return (
      <div
        className={`inline-flex items-center justify-center rounded-2xl bg-white p-3 shadow-lg ${className}`}
      >
        <img
          src={pathFinderLogo}
          alt="PATH FINDER — Plan • Explore • Travel Smarter"
          className="h-24 w-auto object-contain sm:h-28"
        />
      </div>
    );
  }

  if (variant === "auth") {
    return (
      <div className={`flex flex-col items-center ${className}`}>
        <img
          src={pathFinderLogo}
          alt="PATH FINDER — Plan • Explore • Travel Smarter"
          className="h-20 w-auto object-contain"
        />
      </div>
    );
  }

  if (variant === "footer") {
    return (
      <div className={`inline-flex items-center rounded-xl bg-white px-3 py-2 shadow-sm ${className}`}>
        <img
          src={pathFinderLogo}
          alt="PATH FINDER — Plan • Explore • Travel Smarter"
          className="h-12 w-auto object-contain"
        />
      </div>
    );
  }

  // Default: compact navbar lockup preserving the full original logo + accessible text
  return (
    <div className={`flex items-center gap-3 ${className}`}>
      <img
        src={pathFinderLogo}
        alt="PATH FINDER logo"
        className="h-11 w-auto shrink-0 rounded-lg bg-white object-contain"
      />
      <div className="hidden sm:block">
        <span className="block text-base font-extrabold tracking-wide text-navy-900">
          PATH <span className="text-warm-500">FINDER</span>
        </span>
        <span className="block text-[11px] font-medium text-slate-500">
          Plan • Explore • Travel Smarter
        </span>
      </div>
    </div>
  );
}
