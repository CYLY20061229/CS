package edu.course.creation;

public final class EquipmentPermit implements Permit {
    @Override
    public String render(Booking booking) {
        return "EQUIPMENT:" + booking.id() + ":" + booking.resource();
    }
}
