package edu.course.activity;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;

class CommandExecutorTest {
    @Test
    void recordsRequestNumberAndSuccessfulResult() {
        InMemoryCommandExecutionLog log = new InMemoryCommandExecutionLog();
        CommandExecutor executor = new CommandExecutor(log);
        ApplicationResult expected = new ApplicationResult("A-1", "ACCEPTED");
        Command<ApplicationResult> command = command("REQ-1", expected);

        ApplicationResult actual = executor.execute(command);

        assertSame(expected, actual);
        assertEquals(1, log.count());
        assertEquals(
                new CommandExecution("REQ-1", CommandOutcome.SUCCESS, "ACCEPTED"),
                log.lastExecution()
        );
    }

    @Test
    void recordsFailureReasonAndRethrowsFailure() {
        InMemoryCommandExecutionLog log = new InMemoryCommandExecutionLog();
        CommandExecutor executor = new CommandExecutor(log);
        Command<ApplicationResult> command = new Command<>() {
            @Override
            public String requestId() {
                return "REQ-2";
            }

            @Override
            public ApplicationResult execute() {
                throw new IllegalStateException("VENUE_CONFLICT");
            }
        };

        IllegalStateException error = assertThrows(
                IllegalStateException.class,
                () -> executor.execute(command)
        );

        assertEquals("VENUE_CONFLICT", error.getMessage());
        assertEquals(
                new CommandExecution("REQ-2", CommandOutcome.FAILURE, "VENUE_CONFLICT"),
                log.lastExecution()
        );
    }

    private Command<ApplicationResult> command(String requestId, ApplicationResult result) {
        return new Command<>() {
            @Override
            public String requestId() {
                return requestId;
            }

            @Override
            public ApplicationResult execute() {
                return result;
            }
        };
    }
}
