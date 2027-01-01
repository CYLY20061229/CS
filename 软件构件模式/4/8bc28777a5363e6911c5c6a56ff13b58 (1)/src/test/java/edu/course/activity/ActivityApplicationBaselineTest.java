package edu.course.activity;

import java.math.BigDecimal;
import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class ActivityApplicationBaselineTest {
    private ActivityApplication app(String title, BigDecimal budget) {
        return new ActivityApplication(
                "A-1",
                "U-1",
                title,
                "HALL",
                LocalDate.of(2026, 10, 20),
                budget
        );
    }

    @Test
    void submitHappyPathCoordinatesAll() {
        InMemoryApplicationRepository repository = new InMemoryApplicationRepository();
        AtomicInteger calls = new AtomicInteger();
        ActivityApplicationService service = service(
                repository,
                (venue, date) -> true,
                (applicantId, applicationId) -> calls.incrementAndGet(),
                applicationId -> calls.incrementAndGet(),
                (venue, date) -> calls.incrementAndGet()
        );

        ApplicationResult result = service.submit(
                app("活动", new BigDecimal("1000")),
                new Applicant("U-1", true)
        );

        assertEquals("ACCEPTED", result.status());
        assertEquals(1, repository.count());
        assertEquals(3, calls.get());
    }

    @Test
    void inactiveApplicantRejectedWithoutSaving() {
        InMemoryApplicationRepository repository = new InMemoryApplicationRepository();
        ActivityApplicationService service = service(repository, (venue, date) -> true);

        assertThrows(IllegalStateException.class, () -> service.submit(
                app("活动", BigDecimal.ONE),
                new Applicant("U-1", false)
        ));

        assertEquals(0, repository.count());
    }

    @Test
    void venueConflictRejected() {
        ActivityApplicationService service = service(
                new InMemoryApplicationRepository(),
                (venue, date) -> false
        );

        IllegalStateException error = assertThrows(IllegalStateException.class, () -> service.submit(
                app("活动", BigDecimal.ONE),
                new Applicant("U-1", true)
        ));

        assertEquals("VENUE_CONFLICT", error.getMessage());
    }

    @Test
    void overBudgetRejected() {
        ActivityApplicationService service = service(
                new InMemoryApplicationRepository(),
                (venue, date) -> true
        );

        IllegalStateException error = assertThrows(IllegalStateException.class, () -> service.submit(
                app("活动", new BigDecimal("10001")),
                new Applicant("U-1", true)
        ));

        assertEquals("BUDGET_EXCEEDED", error.getMessage());
    }

    @Test
    void missingTitleRejected() {
        ActivityApplicationService service = service(
                new InMemoryApplicationRepository(),
                (venue, date) -> true
        );

        IllegalArgumentException error = assertThrows(IllegalArgumentException.class, () -> service.submit(
                app("  ", BigDecimal.ONE),
                new Applicant("U-1", true)
        ));

        assertEquals("TITLE_REQUIRED", error.getMessage());
    }

    private ActivityApplicationService service(
            ApplicationRepository repository,
            VenueSchedule schedule
    ) {
        return service(repository, schedule, (user, application) -> {
        }, application -> {
        }, (venue, date) -> {
        });
    }

    private ActivityApplicationService service(
            ApplicationRepository repository,
            VenueSchedule schedule,
            NotificationService notification,
            AuditService audit,
            CalendarService calendar
    ) {
        ApplicationCheckChain checks = new ApplicationCheckChain(List.of(
                new BasicInformationCheck(),
                new ApplicantEligibilityCheck(),
                new VenueConflictCheck(schedule),
                new BudgetCheck()
        ));
        ApplicationEventPublisher publisher = new ApplicationEventPublisher(List.of(
                new NotificationObserver(notification),
                new AuditObserver(audit),
                new CalendarObserver(calendar)
        ), failure -> {
        });
        return new ActivityApplicationService(
                repository,
                checks,
                publisher,
                Clock.fixed(Instant.parse("2026-10-18T08:00:00Z"), ZoneOffset.UTC),
                () -> "EVT-1"
        );
    }
}
