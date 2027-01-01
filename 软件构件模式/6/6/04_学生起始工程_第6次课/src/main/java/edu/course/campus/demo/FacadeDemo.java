package edu.course.campus.demo;

import edu.course.campus.adapter.LegacyCampusAdapter;
import edu.course.campus.adapter.LegacyCampusClient;
import edu.course.campus.bridge.MessageChannel;
import edu.course.campus.composite.ResourceGroup;
import edu.course.campus.composite.ResourceItem;
import edu.course.campus.decorator.BasicVenue;
import edu.course.campus.decorator.CleaningDecorator;
import edu.course.campus.decorator.GuidanceDecorator;
import edu.course.campus.decorator.VenueService;
import edu.course.campus.facade.ActivityFacade;
import edu.course.campus.facade.RegistrationRepository;
import edu.course.campus.facade.RegistrationResult;

public class FacadeDemo {
    public static void main(String[] args) {
        ResourceGroup display = new ResourceGroup("展示设备组");
        display.add(new ResourceItem("投影仪", 8000));
        display.add(new ResourceItem("幕布", 2000));
        ResourceGroup all = new ResourceGroup("活动设备包");
        all.add(display);
        all.add(new ResourceItem("音响", 3000));

        VenueService venue = new CleaningDecorator(
                new GuidanceDecorator(new BasicVenue()));
        MessageChannel channel = new LegacyCampusAdapter(
                new LegacyCampusClient(), "student-601");
        RegistrationRepository repository = new RegistrationRepository();
        RegistrationResult result = new ActivityFacade(repository, channel)
                .register("A-601", all, venue);

        System.out.println("设备金额:" + result.getRecord().getItemCost());
        System.out.println("场地服务费:" + result.getRecord().getServiceCost());
        System.out.println("总额:" + result.getRecord().getTotal());
        System.out.println("登记条数:" + repository.size());
        System.out.println(result.getMessage());
    }
}
