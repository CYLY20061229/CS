package edu.course.activity;

import java.math.BigDecimal;
import java.time.Clock;
import java.time.LocalDate;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;

public final class Class04Application {
    private Class04Application() {
    }

    public static void main(String[] args) {
        InMemoryApplicationRepository repository = new InMemoryApplicationRepository();
        InMemoryCommandExecutionLog commandLog = new InMemoryCommandExecutionLog();
        InMemoryEventFailureLog eventFailureLog = new InMemoryEventFailureLog();
        AtomicInteger notifications = new AtomicInteger();
        AtomicInteger audits = new AtomicInteger();
        AtomicInteger calendarEntries = new AtomicInteger();

        ApplicationCheckChain checks = new ApplicationCheckChain(List.of(
                new BasicInformationCheck(),
                new ApplicantEligibilityCheck(),
                new VenueConflictCheck((venue, date) -> true),
                new BudgetCheck()
        ));
        ApplicationEventPublisher publisher = new ApplicationEventPublisher(List.of(
                new NotificationObserver((applicantId, applicationId) -> notifications.incrementAndGet()),
                new AuditObserver(applicationId -> audits.incrementAndGet()),
                new CalendarObserver((venue, date) -> calendarEntries.incrementAndGet())
        ), eventFailureLog);
        ActivityApplicationService service = new ActivityApplicationService(
                repository,
                checks,
                publisher,
                Clock.systemUTC(),
                () -> "EVT-" + UUID.randomUUID()
        );

        ActivityApplication application = new ActivityApplication(
                "A-100",
                "U-1",
                "开源技术交流会",
                "报告厅",
                LocalDate.of(2026, 10, 20),
                new BigDecimal("2800")
        );
        CommandExecutor executor = new CommandExecutor(commandLog);
        ApplicationResult result = executor.execute(new SubmitActivityCommand(
                "REQ-100",
                service,
                application,
                new Applicant("U-1", true)
        ));

        System.out.println("application=" + result.applicationId());
        System.out.println("status=" + result.status());
        System.out.println("saved=" + repository.count());
        System.out.println("notifications=" + notifications.get());
        System.out.println("audits=" + audits.get());
        System.out.println("calendarEntries=" + calendarEntries.get());
        System.out.println("request=" + commandLog.lastExecution());
        System.out.println("eventFailures=" + eventFailureLog.count());
    }
}
