package edu.course.creation;
public final class Class05Application {
    public static void main(String[] args) {
        BookingService service=new BookingService();
        Booking booking=new Booking("B-501","R-101");
        System.out.println(service.issue("ROOM",booking));
        System.out.println(service.issue("EQUIPMENT",booking));
    }
}
