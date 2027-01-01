package edu.course.practice.app;

import edu.course.practice.task.*;

public class ManualTask {
    public static void main(String[] args) {
        // 手动创建并注入依赖；这里没有启动Spring容器。
        VenueStore store = new VenueStore();
        NoticeSender sender = new CampusNoticeSender();
        VenueService service = new VenueService(store, sender);
        String receipt = service.reserve("A-801", "教学楼201", "小林");
        System.out.println("回执:" + receipt);
        System.out.println("登记条数:" + service.getRegisteredCount());
    }
}
