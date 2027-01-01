package edu.course.creation;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class AbstractFactoryTest {
    private final Booking booking = new Booking("B-501", "R-101");

    @Test
    void roomFamilyAcceptsOnlyTimeProof() {
        BookingKitService service = new BookingKitService(new RoomKitFactory());
        assertEquals("ROOM:B-501:R-101", service.issue(booking, "TIME_OK"));
        assertRejected(service, "TRAINING_OK");
        assertRejected(service, null);
    }

    @Test
    void equipmentFamilyAcceptsOnlyTrainingProof() {
        BookingKitService service = new BookingKitService(new EquipmentKitFactory());
        assertEquals("EQUIPMENT:B-501:R-101", service.issue(booking, "TRAINING_OK"));
        assertRejected(service, "TIME_OK");
        assertRejected(service, null);
    }

    @Test
    void nullBookingIsRejectedBeforeProofCheck() {
        IllegalArgumentException error = assertThrows(IllegalArgumentException.class,
                () -> new BookingKitService(new RoomKitFactory()).issue(null, "WRONG"));
        assertEquals("BOOKING_REQUIRED", error.getMessage());
    }

    @Test
    void thirdFamilyReusesOriginalClient() {
        BookingKitFactory studyFamily = new BookingKitFactory() {
            @Override
            public Permit createPermit() {
                return value -> "STUDY:" + value.id() + ":" + value.resource();
            }

            @Override
            public Checklist createChecklist() {
                return "MEMBER_OK"::equals;
            }
        };
        BookingKitService service = new BookingKitService(studyFamily);

        assertEquals("STUDY:B-501:R-101", service.issue(booking, "MEMBER_OK"));
        assertRejected(service, "TIME_OK");
    }

    private void assertRejected(BookingKitService service, String proof) {
        IllegalArgumentException error = assertThrows(
                IllegalArgumentException.class, () -> service.issue(booking, proof));
        assertEquals("CHECK_REJECTED", error.getMessage());
    }
}
