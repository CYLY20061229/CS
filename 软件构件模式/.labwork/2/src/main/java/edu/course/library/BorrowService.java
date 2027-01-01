package edu.course.library;

public class BorrowService {
    private final BorrowStore store;
    private final Notifier notifier;

    public BorrowService(BorrowStore store, Notifier notifier) {
        this.store = store;
        this.notifier = notifier;
    }

    public void borrowBook(String userId, String bookId) {
        User user = store.findUser(userId);
        if (user == null) throw new IllegalArgumentException("User not found");
        BookCopy book = store.findBook(bookId);
        if (book == null) throw new IllegalArgumentException("Book not found");

        book.requireAvailable();
        long activeBorrowings = store.countActiveBorrowings(userId);
        user.checkBorrowLimit(activeBorrowings);
        book.borrow();
        store.saveLoan(book, new BorrowRecord(userId, bookId));
        notifier.send(user, "Borrow success: " + bookId);
    }

    public void returnBook(String userId, String bookId) {
        BorrowRecord record = store.findBorrowRecord(userId, bookId);
        if (record == null || record.isReturned()) {
            throw new IllegalStateException("No active borrowing");
        }
        BookCopy book = store.findBook(bookId);
        record.markReturned();
        book.returnCopy();
        store.saveLoan(book, record);
    }
}
