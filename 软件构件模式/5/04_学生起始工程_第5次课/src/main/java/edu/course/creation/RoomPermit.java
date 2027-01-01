package edu.course.creation;

public final class RoomPermit implements Permit {
    @Override
    public String render(Booking booking) {
        return "ROOM:" + booking.id() + ":" + booking.resource();
    }
}
