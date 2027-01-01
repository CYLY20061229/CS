package edu.course.library.service;

import edu.course.library.model.User;

@FunctionalInterface
public interface Notifier {
    void send(User user, String message);
}
