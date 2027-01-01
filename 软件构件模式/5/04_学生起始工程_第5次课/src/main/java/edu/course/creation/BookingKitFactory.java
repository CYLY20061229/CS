package edu.course.creation;

public interface BookingKitFactory {
    Permit createPermit();

    Checklist createChecklist();
}
