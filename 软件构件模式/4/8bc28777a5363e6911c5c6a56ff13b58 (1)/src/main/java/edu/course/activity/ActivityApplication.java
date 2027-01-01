package edu.course.activity;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.Objects;
public record ActivityApplication(String id, String applicantId, String title, String venue, LocalDate date, BigDecimal budget) {
  public ActivityApplication { Objects.requireNonNull(id); Objects.requireNonNull(applicantId); Objects.requireNonNull(title); Objects.requireNonNull(venue); Objects.requireNonNull(date); Objects.requireNonNull(budget); }
}
