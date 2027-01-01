
 package edu.course.campus;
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
import edu.course.campus.facade.Registration;
import edu.course.campus.facade.RegistrationRepository;
import edu.course.campus.facade.RegistrationResult;

// 综合入口：通过五种模式完成一次真实的筹备登记。
public class CampusApplication {
    public static void main(String[] args) {
        ResourceGroup display = new ResourceGroup("展示设备组");
        display.add(new ResourceItem("投影仪", 8000));
        display.add(new ResourceItem("幕布", 2000));
        ResourceGroup equipment = new ResourceGroup("活动设备包");
        equipment.add(display);
        equipment.add(new ResourceItem("音响", 3000));

        VenueService venue = new BasicVenue();
        venue = new GuidanceDecorator(venue);
        venue = new CleaningDecorator(venue);

        MessageChannel channel = new LegacyCampusAdapter(
                new LegacyCampusClient(), "student-601");
        RegistrationRepository repository = new RegistrationRepository();
        ActivityFacade facade = new ActivityFacade(repository, channel);
        RegistrationResult result = facade.register("A-601", equipment, venue);
        Registration record = result.getRecord();

        System.out.println("设备金额:" + record.getItemCost());
        System.out.println("场地服务费:" + record.getServiceCost());
        System.out.println("总额:" + record.getTotal());
        System.out.println("登记条数:" + repository.size());
        System.out.println(result.getMessage());
    }
}
