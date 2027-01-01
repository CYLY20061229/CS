package edu.course.creation;
public final class BookingService {
    public String issue(String type, Booking booking) {
        if (booking == null) {
            throw new IllegalArgumentException("BOOKING_REQUIRED");
        }
        BookingJob job = switch (type) {
            case "ROOM" -> new RoomBookingJob();
            case "EQUIPMENT" -> new EquipmentBookingJob();
            default -> throw new IllegalArgumentException("UNKNOWN_TYPE");
        };
        return job.execute(booking);
    }
}
