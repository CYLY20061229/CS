package edu.course.activity;

import java.time.Clock;
import java.time.Instant;
import java.util.function.Supplier;

public final class ActivityApplicationService {
    private final ApplicationRepository repository;
    private final ApplicationCheckChain checks;
    private final ApplicationEventPublisher eventPublisher;
    private final Clock clock;
    private final Supplier<String> eventIdGenerator;

    public ActivityApplicationService(
            ApplicationRepository repository,
            ApplicationCheckChain checks,
            ApplicationEventPublisher eventPublisher,
            Clock clock,
            Supplier<String> eventIdGenerator
    ) {
        this.repository = repository;
        this.checks = checks;
        this.eventPublisher = eventPublisher;
        this.clock = clock;
        this.eventIdGenerator = eventIdGenerator;
    }

    public ApplicationResult submit(ActivityApplication application, Applicant applicant) {
        checks.check(application, applicant);
        repository.save(application);
        eventPublisher.publish(new ApplicationAcceptedEvent(
                eventIdGenerator.get(),
                Instant.now(clock),
                application.id(),
                applicant.id(),
                application.venue(),
                application.date()
        ));
        return new ApplicationResult(application.id(), "ACCEPTED");
    }
}
