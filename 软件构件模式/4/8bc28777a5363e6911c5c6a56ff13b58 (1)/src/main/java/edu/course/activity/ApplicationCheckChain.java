package edu.course.activity;

import java.util.List;

public final class ApplicationCheckChain {
    private final List<ApplicationCheck> checks;

    public ApplicationCheckChain(List<ApplicationCheck> checks) {
        this.checks = List.copyOf(checks);
    }

    public void check(ActivityApplication application, Applicant applicant) {
        for (ApplicationCheck check : checks) {
            check.check(application, applicant);
        }
    }
}
