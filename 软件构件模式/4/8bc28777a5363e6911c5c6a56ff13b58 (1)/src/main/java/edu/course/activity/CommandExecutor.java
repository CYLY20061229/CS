package edu.course.activity;

public final class CommandExecutor {
    private final CommandExecutionLog executionLog;

    public CommandExecutor(CommandExecutionLog executionLog) {
        this.executionLog = executionLog;
    }

    public <R> R execute(Command<R> command) {
        try {
            R result = command.execute();
            executionLog.record(new CommandExecution(
                    command.requestId(),
                    CommandOutcome.SUCCESS,
                    successDetail(result)
            ));
            return result;
        } catch (RuntimeException error) {
            String reason = error.getMessage() == null
                    ? error.getClass().getSimpleName()
                    : error.getMessage();
            executionLog.record(new CommandExecution(
                    command.requestId(),
                    CommandOutcome.FAILURE,
                    reason
            ));
            throw error;
        }
    }

    private String successDetail(Object result) {
        if (result instanceof ApplicationResult applicationResult) {
            return applicationResult.status();
        }
        return "SUCCESS";
    }
}
