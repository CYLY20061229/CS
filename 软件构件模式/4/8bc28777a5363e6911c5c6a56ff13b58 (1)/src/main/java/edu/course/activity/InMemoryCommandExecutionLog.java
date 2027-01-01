package edu.course.activity;

import java.util.ArrayList;
import java.util.List;

public final class InMemoryCommandExecutionLog implements CommandExecutionLog {
    private final List<CommandExecution> executions = new ArrayList<>();

    @Override
    public void record(CommandExecution execution) {
        executions.add(execution);
    }

    public int count() {
        return executions.size();
    }

    public CommandExecution lastExecution() {
        return executions.get(executions.size() - 1);
    }
}
