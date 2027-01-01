package edu.course.activity;

public final class VenueConflictCheck implements ApplicationCheck {
    private final VenueSchedule venueSchedule;

    public VenueConflictCheck(VenueSchedule venueSchedule) {
        this.venueSchedule = venueSchedule;
    }

    @Override
    public void check(ActivityApplication application, Applicant applicant) {
        if (!venueSchedule.isAvailable(application.venue(), application.date())) {
            throw new IllegalStateException("VENUE_CONFLICT");
        }
    }
}
