package edu.course.practice.app;

import edu.course.practice.manual.*;

public class ManualDemo {
    public static void main(String[] args) {
        VenueStore store = new VenueStore();
        NoticeSender sender = new CampusNoticeSender();
        VenueService service = new VenueService(store, sender);
        String receipt = service.reserve("A-801", "教学楼201", "小林");
        System.out.println("回执:" + receipt);
        System.out.println("登记条数:" + service.getRegisteredCount());
    }
}
