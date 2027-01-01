package edu.course.creation;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.junit.jupiter.api.Assertions.assertThrows;

class FactoryMethodTest {
    @Test
    void roomJobCreatesAndUsesRoomPermit() {
        RoomBookingJob job = new RoomBookingJob();
        assertInstanceOf(RoomPermit.class, job.createPermit());
        assertEquals("ROOM:B-501:R-101", job.execute(new Booking("B-501", "R-101")));
    }

    @Test
    void equipmentJobCreatesAndUsesEquipmentPermit() {
        EquipmentBookingJob job = new EquipmentBookingJob();
        assertInstanceOf(EquipmentPermit.class, job.createPermit());
        assertEquals("EQUIPMENT:B-501:R-101", job.execute(new Booking("B-501", "R-101")));
    }

    @Test
    void commonExecuteRejectsNullBooking() {
        IllegalArgumentException error = assertThrows(
                IllegalArgumentException.class, () -> new RoomBookingJob().execute(null));
        assertEquals("BOOKING_REQUIRED", error.getMessage());
    }

    @Test
    void serviceRejectsNullBookingBeforeDispatch() {
        IllegalArgumentException error = assertThrows(
                IllegalArgumentException.class, () -> new BookingService().issue("ROOM", null));
        assertEquals("BOOKING_REQUIRED", error.getMessage());
    }

    @Test
    void thirdProductReusesCommonExecuteWithoutModification() {
        class StudyPermit implements Permit {
            @Override
            public String render(Booking booking) {
                return "STUDY:" + booking.id() + ":" + booking.resource();
            }
        }
        class StudyBookingJob extends BookingJob {
            @Override
            public Permit createPermit() {
                return new StudyPermit();
            }
        }

        assertEquals("STUDY:B-502:S-201",
                new StudyBookingJob().execute(new Booking("B-502", "S-201")));
    }
}
