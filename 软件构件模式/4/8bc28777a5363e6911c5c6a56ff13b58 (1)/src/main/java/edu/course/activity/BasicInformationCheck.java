package edu.course.activity;

public final class BasicInformationCheck implements ApplicationCheck {
    @Override
    public void check(ActivityApplication application, Applicant applicant) {
        if (application.title().isBlank()) {
            throw new IllegalArgumentException("TITLE_REQUIRED");
        }
    }
}
