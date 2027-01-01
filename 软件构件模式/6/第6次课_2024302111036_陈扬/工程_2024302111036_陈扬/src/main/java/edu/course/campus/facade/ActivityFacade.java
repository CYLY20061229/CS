package edu.course.campus.facade;

import edu.course.campus.bridge.MessageChannel;
import edu.course.campus.bridge.RegisteredNotice;
import edu.course.campus.composite.ActivityItem;
import edu.course.campus.decorator.VenueService;

/** 协调求价、保存与通知的统一登记入口。 */
public class ActivityFacade {
    private final RegistrationRepository repository;
    private final MessageChannel channel;

    public ActivityFacade(RegistrationRepository repository, MessageChannel channel) {
        this.repository = repository;
        this.channel = channel;
    }

    public RegistrationResult register(String id, ActivityItem items, VenueService service) {
        int itemCost = items.price();
        int serviceCost = service.cost();
        Registration record = new Registration(id, itemCost, serviceCost);
        repository.save(record);
        String message = new RegisteredNotice(channel).send(id);
        return new RegistrationResult(record, message);
    }
}
