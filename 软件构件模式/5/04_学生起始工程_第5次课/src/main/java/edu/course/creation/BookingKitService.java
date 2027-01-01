package edu.course.creation;

import java.util.Objects;

public final class BookingKitService {
    private final Permit permit;
    private final Checklist checklist;

    public BookingKitService(BookingKitFactory factory) {
        Objects.requireNonNull(factory, "FACTORY_REQUIRED");
        this.permit = Objects.requireNonNull(factory.createPermit(), "PERMIT_REQUIRED");
        this.checklist = Objects.requireNonNull(factory.createChecklist(), "CHECKLIST_REQUIRED");
    }

    public String issue(Booking booking, String proof) {
        if (booking == null) {
            throw new IllegalArgumentException("BOOKING_REQUIRED");
        }
        if (!checklist.accepts(proof)) {
            throw new IllegalArgumentException("CHECK_REJECTED");
        }
        return permit.render(booking);
    }
}
