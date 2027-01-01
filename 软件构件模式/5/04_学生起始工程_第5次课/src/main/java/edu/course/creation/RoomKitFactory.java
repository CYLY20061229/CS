package edu.course.creation;

public final class RoomKitFactory implements BookingKitFactory {
    @Override
    public Permit createPermit() {
        return new RoomPermit();
    }

    @Override
    public Checklist createChecklist() {
        return new RoomChecklist();
    }
}
