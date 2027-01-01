package edu.course.library.external;

import edu.course.library.model.User;
import edu.course.library.service.Notifier;

public final class EmailNotifier implements Notifier {
    @Override
    public void send(User user, String message) {
        if (user.getEmail() == null || user.getEmail().isBlank()) {
            System.out.println("[Email] Missing address for " + user.getId());
            return;
        }
        System.out.println("[Email] " + user.getEmail() + " <- " + message);
    }
}
