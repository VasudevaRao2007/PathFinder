import { useState } from "react";
import { formatCurrency, safeArray, safeText } from "../utils/formatters";
import HotelCard from "./HotelCard";
import HotelDetails from "./HotelDetails";

export default function HotelComparison({ accommodation, hotelDetails, currency = "INR" }) {
  const [compareList, setCompareList] = useState([]);
  const [focusedHotel, setFocusedHotel] = useState(null);

  const detailHotels = safeArray(hotelDetails?.hotels);
  const recHotels = safeArray(accommodation?.recommendations);
  const stays = detailHotels.length > 0 ? detailHotels : recHotels;

  const toggleCompare = (hotel) => {
    setCompareList((prev) => {
      const exists = prev.some((h) => h.name === hotel.name);
      if (exists) return prev.filter((h) => h.name !== hotel.name);
      if (prev.length >= 3) return [...prev.slice(1), hotel];
      return [...prev, hotel];
    });
  };

  if (stays.length === 0) {
    return (
      <div className="card-surface p-6 text-sm text-slate-600">
        {safeText(
          hotelDetails?.reason,
          "No hotel records were returned for this destination from the backend."
        )}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {accommodation?.accommodation_strategy && (
        <div className="rounded-2xl border border-tealbrand-100 bg-tealbrand-50/70 p-4 text-sm text-navy-900">
          <strong className="font-semibold text-tealbrand-700">Accommodation Strategy: </strong>
          {safeText(accommodation.accommodation_strategy)}
        </div>
      )}

      {focusedHotel && (
        <HotelDetails
          hotel={focusedHotel}
          currency={currency}
          onClose={() => setFocusedHotel(null)}
        />
      )}

      {compareList.length >= 2 && (
        <div className="card-surface p-6">
          <div className="flex items-center justify-between">
            <h3 className="text-base font-bold text-navy-900">
              Side-by-Side Hotel Comparison ({compareList.length} selected)
            </h3>
            <button
              type="button"
              onClick={() => setCompareList([])}
              className="text-xs font-semibold text-slate-500 hover:text-navy-900"
            >
              Clear comparison
            </button>
          </div>
          <div className="mt-4 overflow-x-auto">
            <table className="w-full min-w-[540px] text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-2 pr-4">Property</th>
                  <th className="py-2 pr-4">Category</th>
                  <th className="py-2 pr-4">Rating</th>
                  <th className="py-2 pr-4">Nightly Rate</th>
                  <th className="py-2 pr-4">Breakfast</th>
                  <th className="py-2">Center Distance</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {compareList.map((h, idx) => (
                  <tr key={h.hotel_id || `${safeText(h.name)}-${idx}`}>
                    <td className="py-2.5 pr-4 font-bold text-navy-900">{safeText(h.name)}</td>
                    <td className="py-2.5 pr-4">{safeText(h.category)}</td>
                    <td className="py-2.5 pr-4">{safeText(h.guest_rating, "—")}/5</td>
                    <td className="py-2.5 pr-4 font-semibold">
                      {formatCurrency(
                        h.total_price_per_night_inr ?? h.price_per_night_inr,
                        currency
                      )}
                    </td>
                    <td className="py-2.5 pr-4">{h.breakfast_included ? "Included" : "Extra"}</td>
                    <td className="py-2.5">{h.distance_to_city_center_km ?? "—"} km</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {stays.map((hotel, idx) => (
          <HotelCard
            key={hotel?.hotel_id || idx}
            hotel={hotel}
            currency={currency}
            selectedForCompare={compareList.some((h) => h.name === hotel?.name)}
            onToggleCompare={toggleCompare}
            onViewDetails={setFocusedHotel}
          />
        ))}
      </div>
    </div>
  );
}
