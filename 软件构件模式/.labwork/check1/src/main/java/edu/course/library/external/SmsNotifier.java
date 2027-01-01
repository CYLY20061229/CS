package edu.course.library.external;

import edu.course.library.model.User;
import edu.course.library.service.Notifier;

public final class SmsNotifier implements Notifier {
    private final LegacySmsClient client = new LegacySmsClient();

    @Override
    public void send(User user, String message) {
        client.sendText(user.getPhone(), message, 1);
    }
}
