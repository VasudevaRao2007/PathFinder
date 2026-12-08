import RentalResults from "./rentals/RentalResults";

export default function VehicleRental({
  rentals,
  currency = "INR",
  preferences = null,
  tripId = null,
}) {
  return (
    <RentalResults
      initialData={rentals}
      preferences={preferences}
      tripId={tripId}
      currency={currency}
    />
  );
}
