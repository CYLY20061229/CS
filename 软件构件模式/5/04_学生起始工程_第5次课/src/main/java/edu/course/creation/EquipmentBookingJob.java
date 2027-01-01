package edu.course.creation;

public final class EquipmentBookingJob extends BookingJob {
    @Override
    public Permit createPermit() {
        return new EquipmentPermit();
    }
}
