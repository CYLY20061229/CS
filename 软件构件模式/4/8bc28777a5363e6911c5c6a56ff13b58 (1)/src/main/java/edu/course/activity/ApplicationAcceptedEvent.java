package edu.course.activity;

import java.time.Instant;
import java.time.LocalDate;

public record ApplicationAcceptedEvent(
        String eventId,
        Instant occurredAt,
        String applicationId,
        String applicantId,
        String venue,
        LocalDate date
) {
}
