package edu.course.creation;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class BookingRequestTest {
    @Test
    void defaultValuesAreApplied() {
        BookingRequest request = new BookingRequest.Builder("B-501", "R-101").build();
        assertEquals("B-501", request.id());
        assertEquals("R-101", request.resource());
        assertEquals(1, request.participants());
        assertFalse(request.projector());
        assertEquals("", request.note());
    }

    @Test
    void explicitOptionsArePreserved() {
        BookingRequest request = new BookingRequest.Builder("B-501", "R-101")
                .participants(2)
                .projector(true)
                .note("课程讨论")
                .build();
        assertEquals(2, request.participants());
        assertTrue(request.projector());
        assertEquals("课程讨论", request.note());
    }

    @Test
    void participantBoundariesOneAndNinetyNineAreValid() {
        assertEquals(1, new BookingRequest.Builder("B", "R").participants(1).build().participants());
        assertEquals(99, new BookingRequest.Builder("B", "R").participants(99).build().participants());
    }

    @Test
    void participantZeroIsRejected() {
        assertError("PARTICIPANTS_RANGE",
                () -> new BookingRequest.Builder("B", "R").participants(0).build());
    }

    @Test
    void participantOneHundredIsRejected() {
        assertError("PARTICIPANTS_RANGE",
                () -> new BookingRequest.Builder("B", "R").participants(100).build());
    }

    @Test
    void nullAndBlankIdAreRejectedAtBuild() {
        assertError("ID_REQUIRED", () -> new BookingRequest.Builder(null, "R").build());
        assertError("ID_REQUIRED", () -> new BookingRequest.Builder("  ", "R").build());
    }

    @Test
    void nullAndBlankResourceAreRejectedAtBuild() {
        assertError("RESOURCE_REQUIRED", () -> new BookingRequest.Builder("B", null).build());
        assertError("RESOURCE_REQUIRED", () -> new BookingRequest.Builder("B", "\t").build());
    }

    @Test
    void nullNoteIsRejected() {
        assertError("NOTE_NULL", () -> new BookingRequest.Builder("B", "R").note(null).build());
    }

    @Test
    void reusedBuilderCreatesIndependentProducts() {
        BookingRequest.Builder builder = new BookingRequest.Builder("B", "R").participants(2).note("最初");
        BookingRequest first = builder.build();
        BookingRequest second = builder.participants(8).projector(true).note("后来").build();

        assertNotSame(first, second);
        assertEquals(2, first.participants());
        assertFalse(first.projector());
        assertEquals("最初", first.note());
        assertEquals(8, second.participants());
        assertTrue(second.projector());
        assertEquals("后来", second.note());
    }

    private void assertError(String expectedMessage, Runnable action) {
        IllegalArgumentException error = assertThrows(IllegalArgumentException.class, action::run);
        assertEquals(expectedMessage, error.getMessage());
    }
}
