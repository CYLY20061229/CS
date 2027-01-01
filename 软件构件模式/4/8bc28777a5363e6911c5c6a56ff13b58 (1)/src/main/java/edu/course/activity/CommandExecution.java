package edu.course.activity;

public record CommandExecution(String requestId, CommandOutcome outcome, String detail) {
}
