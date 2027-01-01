package edu.course.practice.template;

import org.springframework.stereotype.Service;

@Service
public class VenueService {
    private final VenueStore store;
    private final NoticeSender sender;

    // 只有一个构造器，Spring可直接使用，无需写@Autowired。
    public VenueService(VenueStore store, NoticeSender sender) {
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
