package edu.course.practice.template.business;

import org.springframework.stereotype.Service;
@Service
public class ActivityService implements ActivityOperations {
    private final ActivityStore store;
    private final NoticeSender sender;
    public ActivityService(ActivityStore store, NoticeSender sender) {
        this.store = store;
        this.sender = sender;
    }
    public String register(String id, String leader) {
        store.save(id);
        String receipt = "活动已登记:" + id;
        sender.send(leader, receipt);
        return receipt;
    }
    public int getRegisteredCount() { return store.count(); }
}
