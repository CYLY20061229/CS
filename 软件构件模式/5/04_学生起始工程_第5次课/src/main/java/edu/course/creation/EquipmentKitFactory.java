package edu.course.creation;

public final class EquipmentKitFactory implements BookingKitFactory {
    @Override
    public Permit createPermit() {
        return new EquipmentPermit();
    }

    @Override
    public Checklist createChecklist() {
        return new EquipmentChecklist();
    }
}
