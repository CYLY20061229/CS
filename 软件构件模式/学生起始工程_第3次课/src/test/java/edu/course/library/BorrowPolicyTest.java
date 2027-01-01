package edu.course.library;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class BorrowPolicyTest {
    private final BookCopy standardBook = new BookCopy("B", false);
    private final BookCopy restrictedBook = new BookCopy("R", true);

    @Test
    void studentRuleIsIndependentAndHasFiveBookLimit() {
        BorrowPolicy policy = new StudentBorrowPolicy();

        assertEquals(30, policy.loanDays(standardBook, 0));
        assertEquals("RESTRICTED", errorMessage(() -> policy.loanDays(restrictedBook, 0)));
        assertBoundary(policy, 5);
    }

    @Test
    void teacherRuleIsIndependentAndHasTenBookLimit() {
        BorrowPolicy policy = new TeacherBorrowPolicy();

        assertEquals(90, policy.loanDays(standardBook, 0));
        assertEquals(90, policy.loanDays(restrictedBook, 0));
        assertBoundary(policy, 10);
    }

    @Test
    void vipRuleIsIndependentAndHasFifteenBookLimit() {
        BorrowPolicy policy = new VipBorrowPolicy();

        assertEquals(60, policy.loanDays(standardBook, 0));
        assertEquals(30, policy.loanDays(restrictedBook, 0));
        assertBoundary(policy, 15);
    }

    private void assertBoundary(BorrowPolicy policy, int limit) {
        assertDoesNotThrow(() -> policy.loanDays(standardBook, limit - 1));
        assertEquals("LIMIT", errorMessage(() -> policy.loanDays(standardBook, limit)));
    }

    private String errorMessage(Runnable operation) {
        return assertThrows(IllegalStateException.class, operation::run).getMessage();
    }
}
