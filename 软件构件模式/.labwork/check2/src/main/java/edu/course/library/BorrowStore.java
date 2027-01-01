package edu.course.library;

public interface BorrowStore {
    User findUser(String userId);
    BookCopy findBook(String bookId);
    long countActiveBorrowings(String userId);
    BorrowRecord findBorrowRecord(String userId, String bookId);

    // 借出和归还都需保存复本及对应记录。
    void saveLoan(BookCopy book, BorrowRecord record);
}
