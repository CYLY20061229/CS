package edu.course.activity;

public interface Command<R> {
    String requestId();

    R execute();
}
