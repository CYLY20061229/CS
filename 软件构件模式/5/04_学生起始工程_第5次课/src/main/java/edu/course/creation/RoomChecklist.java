package edu.course.creation;

public final class RoomChecklist implements Checklist {
    @Override
    public boolean accepts(String proof) {
        return "TIME_OK".equals(proof);
    }
}
