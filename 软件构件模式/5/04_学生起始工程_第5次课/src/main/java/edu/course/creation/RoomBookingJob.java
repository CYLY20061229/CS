package edu.course.creation;

public final class RoomBookingJob extends BookingJob {
    @Override
    public Permit createPermit() {
        return new RoomPermit();
    }
}
