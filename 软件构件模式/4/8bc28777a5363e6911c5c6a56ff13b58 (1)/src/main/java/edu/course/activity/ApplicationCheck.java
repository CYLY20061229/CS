package edu.course.activity;

@FunctionalInterface
public interface ApplicationCheck {
    void check(ActivityApplication application, Applicant applicant);
}
