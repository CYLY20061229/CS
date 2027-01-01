package edu.course.library;

public final class EmailNotifier implements Notifier {
    @Override
    public void send(User recipient, String message) {
        System.out.println("[Email] " + recipient.getEmail() + " <- " + message);
    }
}
