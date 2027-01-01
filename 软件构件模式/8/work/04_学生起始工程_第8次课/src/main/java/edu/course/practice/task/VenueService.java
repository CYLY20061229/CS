package edu.course.practice.task;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.stereotype.Service;

@Service
public class VenueService {
    private final VenueStore store;
    private final NoticeSender sender;

    // 手动调用时由main传入；Spring装配时用Qualifier选择emailNotice。
    public VenueService(VenueStore store,
                        @Qualifier("emailNotice") NoticeSender sender) {
        this.store = store;
        this.sender = sender;
    }

    public String reserve(String activityId, String room, String leader) {
        store.save(activityId + ":" + room);
        String receipt = "场地已登记:" + activityId + ":" + room;
        sender.send(leader, receipt);
        return receipt;
    }
    public int getRegisteredCount() { return store.count(); }
}
