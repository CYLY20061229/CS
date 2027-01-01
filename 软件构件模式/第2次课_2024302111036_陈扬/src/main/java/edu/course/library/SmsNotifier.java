package edu.course.library;

public final class SmsNotifier implements Notifier {
    private final LegacySmsClient client = new LegacySmsClient();

    @Override
    public void send(User recipient, String message) {
        client.sendText(recipient.getPhone(), message, 1);
    }
}
