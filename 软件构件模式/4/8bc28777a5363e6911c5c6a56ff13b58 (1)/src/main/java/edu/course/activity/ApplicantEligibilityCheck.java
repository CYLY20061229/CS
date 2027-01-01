package edu.course.activity;

public final class ApplicantEligibilityCheck implements ApplicationCheck {
    @Override
    public void check(ActivityApplication application, Applicant applicant) {
        if (!applicant.active()) {
            throw new IllegalStateException("APPLICANT_INACTIVE");
        }
    }
}
