package edu.course.creation;

public final class EquipmentChecklist implements Checklist {
    @Override
    public boolean accepts(String proof) {
        return "TRAINING_OK".equals(proof);
    }
}
