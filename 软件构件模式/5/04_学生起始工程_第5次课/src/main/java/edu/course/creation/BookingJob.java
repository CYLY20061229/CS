package edu.course.creation;

/** Creator with a stable workflow and a factory method for its product. */
public abstract class BookingJob {
    public final String execute(Booking booking) {
        if (booking == null) {
            throw new IllegalArgumentException("BOOKING_REQUIRED");
        }
        return createPermit().render(booking);
    }

    public abstract Permit createPermit();
}
