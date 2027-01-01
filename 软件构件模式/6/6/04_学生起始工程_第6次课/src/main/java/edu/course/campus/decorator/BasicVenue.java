package edu.course.campus.decorator;

/** 基础场地服务。 */
public class BasicVenue implements VenueService {
    public int cost() {
        return 10000;
    }

    public String description() {
        return "场地";
    }

    public void serve(String id) {
        System.out.println("执行场地服务:" + id);
    }
}
