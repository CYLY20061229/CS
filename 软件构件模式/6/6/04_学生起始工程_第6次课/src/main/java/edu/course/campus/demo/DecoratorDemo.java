package edu.course.campus.demo;

import edu.course.campus.decorator.BasicVenue;
import edu.course.campus.decorator.CleaningDecorator;
import edu.course.campus.decorator.GuidanceDecorator;
import edu.course.campus.decorator.VenueService;

public class DecoratorDemo {
    public static void main(String[] args) {
        VenueService basic = new BasicVenue();
        VenueService guidance = new GuidanceDecorator(basic);
        VenueService cleaning = new CleaningDecorator(basic);
        VenueService all = new CleaningDecorator(new GuidanceDecorator(basic));
        VenueService reversed = new GuidanceDecorator(new CleaningDecorator(basic));

        System.out.println(basic.description() + ":" + basic.cost());
        System.out.println(guidance.description() + ":" + guidance.cost());
        System.out.println(cleaning.description() + ":" + cleaning.cost());
        System.out.println(all.description() + ":" + all.cost());
        System.out.println(reversed.description() + ":" + reversed.cost());
        all.serve("A-601");
    }
}
