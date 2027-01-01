package edu.course.activity;

import java.math.BigDecimal;
import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class ApplicationEventTest {
    private static final Instant NOW = Instant.parse("2026-10-18T08:00:00Z");

    @Test
    void publishesOneCompleteEventOnlyAfterSave() {
        List<ApplicationAcceptedEvent> events = new ArrayList<>();
        InMemoryApplicationRepository repository = new InMemoryApplicationRepository();
        ActivityApplicationService service = service(
                repository,
                (venue, date) -> true,
                List.of(observer("capture", event -> {
                    assertEquals(1, repository.count());
                    events.add(event);
                })),
                failure -> {
                }
        );

        service.submit(application("活动", BigDecimal.ONE), new Applicant("U-1", true));

        assertEquals(1, events.size());
        assertEquals(new ApplicationAcceptedEvent(
                "EVT-1",
                NOW,
                "A-1",
                "U-1",
                "HALL",
                LocalDate.of(2026, 10, 20)
        ), events.get(0));
    }

    @Test
    void observerFailureIsRecordedWithoutBlockingOtherObservers() {
        AtomicInteger successfulObservers = new AtomicInteger();
        InMemoryEventFailureLog failures = new InMemoryEventFailureLog();
        ApplicationEventPublisher publisher = new ApplicationEventPublisher(List.of(
                observer("broken", event -> {
                    throw new IllegalStateException("NOTIFICATION_DOWN");
                }),
                observer("audit", event -> successfulObservers.incrementAndGet()),
                observer("calendar", event -> successfulObservers.incrementAndGet())
        ), failures);

        publisher.publish(event());

        assertEquals(2, successfulObservers.get());
        assertEquals(1, failures.count());
        assertEquals(
                new EventDeliveryFailure("EVT-1", "broken", "NOTIFICATION_DOWN"),
                failures.lastFailure()
        );
    }

    @Test
    void everyBusinessRejectionPreventsSaveAndEventPublication() {
        List<RejectionCase> cases = List.of(
                new RejectionCase("  ", true, true, BigDecimal.ONE, "TITLE_REQUIRED"),
                new RejectionCase("活动", false, true, BigDecimal.ONE, "APPLICANT_INACTIVE"),
                new RejectionCase("活动", true, false, BigDecimal.ONE, "VENUE_CONFLICT"),
                new RejectionCase("活动", true, true, new BigDecimal("10001"), "BUDGET_EXCEEDED")
        );

        for (RejectionCase testCase : cases) {
            InMemoryApplicationRepository repository = new InMemoryApplicationRepository();
            AtomicInteger events = new AtomicInteger();
            ActivityApplicationService service = service(
                    repository,
                    (venue, date) -> testCase.venueAvailable,
                    List.of(observer("counter", event -> events.incrementAndGet())),
                    failure -> {
                    }
            );

            RuntimeException error = assertThrows(RuntimeException.class, () -> service.submit(
                    application(testCase.title, testCase.budget),
                    new Applicant("U-1", testCase.applicantActive)
            ));

            assertEquals(testCase.reason, error.getMessage());
            assertEquals(0, repository.count());
            assertEquals(0, events.get());
        }
    }

    @Test
    void saveFailurePreventsEventPublication() {
        AtomicInteger events = new AtomicInteger();
        ApplicationRepository repository = new ApplicationRepository() {
            @Override
            public void save(ActivityApplication application) {
                throw new IllegalStateException("SAVE_FAILED");
            }

            @Override
            public int count() {
                return 0;
            }
        };
        ActivityApplicationService service = service(
                repository,
                (venue, date) -> true,
                List.of(observer("counter", event -> events.incrementAndGet())),
                failure -> {
                }
        );

        IllegalStateException error = assertThrows(IllegalStateException.class, () -> service.submit(
                application("活动", BigDecimal.ONE),
                new Applicant("U-1", true)
        ));

        assertEquals("SAVE_FAILED", error.getMessage());
        assertEquals(0, events.get());
    }

    private ActivityApplicationService service(
            ApplicationRepository repository,
            VenueSchedule schedule,
            List<ApplicationAcceptedObserver> observers,
            EventFailureLog failureLog
    ) {
        ApplicationCheckChain checks = new ApplicationCheckChain(List.of(
                new BasicInformationCheck(),
                new ApplicantEligibilityCheck(),
                new VenueConflictCheck(schedule),
                new BudgetCheck()
        ));
        return new ActivityApplicationService(
                repository,
                checks,
                new ApplicationEventPublisher(observers, failureLog),
                Clock.fixed(NOW, ZoneOffset.UTC),
                () -> "EVT-1"
        );
    }

    private ApplicationAcceptedObserver observer(
            String name,
            java.util.function.Consumer<ApplicationAcceptedEvent> action
    ) {
        return new ApplicationAcceptedObserver() {
            @Override
            public String name() {
                return name;
            }

            @Override
            public void onAccepted(ApplicationAcceptedEvent event) {
                action.accept(event);
            }
        };
    }

    private ActivityApplication application(String title, BigDecimal budget) {
        return new ActivityApplication(
                "A-1",
                "U-1",
                title,
                "HALL",
                LocalDate.of(2026, 10, 20),
                budget
        );
    }

    private ApplicationAcceptedEvent event() {
        return new ApplicationAcceptedEvent(
                "EVT-1",
                NOW,
                "A-1",
                "U-1",
                "HALL",
                LocalDate.of(2026, 10, 20)
        );
    }

    private record RejectionCase(
            String title,
            boolean applicantActive,
            boolean venueAvailable,
            BigDecimal budget,
            String reason
    ) {
    }
}
