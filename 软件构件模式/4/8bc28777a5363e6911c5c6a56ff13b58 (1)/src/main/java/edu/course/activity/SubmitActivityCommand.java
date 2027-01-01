package edu.course.activity;

public record SubmitActivityCommand(
        String requestId,
        ActivityApplicationService service,
        ActivityApplication application,
        Applicant applicant
) implements Command<ApplicationResult> {
    @Override
    public ApplicationResult execute() {
        return service.submit(application, applicant);
    }
}
