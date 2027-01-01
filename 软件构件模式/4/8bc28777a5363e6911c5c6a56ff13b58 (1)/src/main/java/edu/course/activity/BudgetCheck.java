package edu.course.activity;

import java.math.BigDecimal;

public final class BudgetCheck implements ApplicationCheck {
    private static final BigDecimal LIMIT = new BigDecimal("10000");

    @Override
    public void check(ActivityApplication application, Applicant applicant) {
        if (application.budget().compareTo(LIMIT) > 0) {
            throw new IllegalStateException("BUDGET_EXCEEDED");
        }
    }
}
