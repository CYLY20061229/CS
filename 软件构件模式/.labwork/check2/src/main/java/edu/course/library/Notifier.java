package edu.course.library;

@FunctionalInterface
public interface Notifier {
    void send(User recipient, String message);
}
