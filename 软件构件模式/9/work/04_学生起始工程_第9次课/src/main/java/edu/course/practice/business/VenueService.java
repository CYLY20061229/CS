package edu.course.practice.business;

import org.springframework.stereotype.Service;
@Service
public class VenueService implements VenueOperations {
    private final VenueStore store;
    private final NoticeSender sender;
    public VenueService(VenueStore store, NoticeSender sender) {
        this.store = store;
        this.sender = sender;
    }
    public String reserve(String id, String room, String leader) {
        store.save(id + ":" + room);
        String receipt = "场地已登记:" + id + ":" + room;
        sender.send(leader, receipt);
        return receipt;
    }
    public int getRegisteredCount() { return store.count(); }
}
