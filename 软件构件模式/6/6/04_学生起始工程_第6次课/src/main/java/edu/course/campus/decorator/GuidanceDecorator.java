package edu.course.campus.decorator;

/** 在场地服务之前安排现场引导。 */
public class GuidanceDecorator extends VenueDecorator {
    public GuidanceDecorator(VenueService inner) {
        super(inner);
    }

    public int cost() {
        return inner.cost() + 2000;
    }

    public String description() {
        return inner.description() + "+引导";
    }

    public void serve(String id) {
        System.out.println("【引导】安排现场引导:" + id);
        inner.serve(id);
    }
}
