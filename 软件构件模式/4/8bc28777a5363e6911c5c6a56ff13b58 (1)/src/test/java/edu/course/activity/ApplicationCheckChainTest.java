package edu.course.activity;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class ApplicationCheckChainTest {
    @Test
    void executesChecksInConfiguredOrderAndStopsAtFirstRejection() {
        List<String> calls = new ArrayList<>();
        ApplicationCheck basic = recording(calls, "basic");
        ApplicationCheck applicant = (application, user) -> {
            calls.add("applicant");
            throw new IllegalStateException("APPLICANT_INACTIVE");
        };
        ApplicationCheck venue = recording(calls, "venue");
        ApplicationCheck budget = recording(calls, "budget");
        ApplicationCheckChain chain = new ApplicationCheckChain(List.of(
                basic,
                applicant,
                venue,
                budget
        ));

        assertThrows(IllegalStateException.class, () -> chain.check(application(), new Applicant("U-1", false)));

        assertEquals(List.of("basic", "applicant"), calls);
    }

    @Test
    void tenThousandBudgetIsAllowed() {
        BudgetCheck check = new BudgetCheck();

        check.check(application(new BigDecimal("10000")), new Applicant("U-1", true));
    }

    private ApplicationCheck recording(List<String> calls, String name) {
        return (application, applicant) -> calls.add(name);
    }

    private ActivityApplication application() {
        return application(BigDecimal.ONE);
    }

    private ActivityApplication application(BigDecimal budget) {
        return new ActivityApplication(
                "A-1",
                "U-1",
                "活动",
                "HALL",
                LocalDate.of(2026, 10, 20),
                budget
        );
    }
}
