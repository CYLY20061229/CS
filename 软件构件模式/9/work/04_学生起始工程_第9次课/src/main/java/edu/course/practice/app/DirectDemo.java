package edu.course.practice.app;

import edu.course.practice.business.*;
public class DirectDemo {
    public static void main(String[] args) {
        VenueOperations service = new VenueService(
                new VenueStore(), new CampusNoticeSender());
        System.out.println("回执:" + service.reserve("A-901", "教学楼201", "小林"));
        System.out.println("登记条数:" + service.getRegisteredCount());
    }
}
