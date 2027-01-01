package edu.course.library;

import java.util.ArrayList;
import java.util.List;

public class BaselineChecks {
    public static void main(String[] args) {
        normalAndDuplicate();
        limit("STUDENT", 5);
        limit("TEACHER", 10);
        System.out.println("ALL BASELINE CHECKS PASSED");
    }

    static void normalAndDuplicate() {
        Fixture f = new Fixture("STUDENT", 1);
        f.service.borrowBook("U01", "B1");
        check(!f.db.findBook("B1").isAvailable(), "borrow");
        check(f.notifications.calls.equals(List.of("U01/Borrow success: B1")), "notification");
        expect("Book unavailable", () -> f.service.borrowBook("U01", "B1"));
        expect("Book unavailable", () -> f.db.findBook("B1").borrow());
        f.service.returnBook("U01", "B1");
        check(f.db.findBook("B1").isAvailable(), "return");
        check(f.db.countActiveBorrowings("U01") == 0, "active count");
        expect("No active borrowing", () -> f.service.returnBook("U01", "B1"));
        check(f.notifications.calls.size() == 1, "unexpected notification");
    }

    static void limit(String type, int max) {
        Fixture f = new Fixture(type, max + 1);
        for (int i = 1; i <= max; i++) f.service.borrowBook("U01", "B" + i);
        String extra = "B" + (max + 1);
        expect("Borrow limit reached", () -> f.service.borrowBook("U01", extra));
        check(f.db.findBook(extra).isAvailable(), "rejected copy");
        check(f.db.countActiveBorrowings("U01") == max, "limit");
        check(f.notifications.calls.size() == max, "notification count");
        f.service.returnBook("U01", "B1");
        f.service.borrowBook("U01", extra);
        check(f.db.countActiveBorrowings("U01") == max, "quota restored");
    }

    static void expect(String message, Runnable action) {
        try {
            action.run();
            throw new AssertionError("Expected " + message);
        } catch (IllegalStateException error) {
            check(message.equals(error.getMessage()), "Unexpected " + error);
        }
    }

    static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    static class Fixture {
        final InMemoryDatabase db = new InMemoryDatabase();
        final RecordingNotifier notifications = new RecordingNotifier();
        final BorrowService service = new BorrowService(db, notifications);

        Fixture(String type, int copies) {
            db.saveUser(new User("U01", type, "13800000000", "u01@campus.edu"));
            for (int i = 1; i <= copies; i++) db.saveBook(new BookCopy("B" + i));
        }
    }

    static class RecordingNotifier implements Notifier {
        final List<String> calls = new ArrayList<>();

        public void send(User user, String message) {
            calls.add(user.getId() + "/" + message);
        }
    }
}
