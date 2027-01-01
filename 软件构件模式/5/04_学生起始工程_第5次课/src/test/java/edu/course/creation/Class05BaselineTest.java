package edu.course.creation;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
class Class05BaselineTest {
 @Test void roomOutput(){assertEquals("ROOM:B-501:R-101",new BookingService().issue("ROOM",new Booking("B-501","R-101")));}
 @Test void equipmentOutput(){assertEquals("EQUIPMENT:B-501:R-101",new BookingService().issue("EQUIPMENT",new Booking("B-501","R-101")));}
 @Test void unknownType(){assertEquals("UNKNOWN_TYPE",assertThrows(IllegalArgumentException.class,()->new BookingService().issue("OTHER",new Booking("B","R"))).getMessage());}
 @Test void invalidBooking(){assertThrows(IllegalArgumentException.class,()->new Booking(" ","R"));assertThrows(IllegalArgumentException.class,()->new Booking("B",null));}
}
