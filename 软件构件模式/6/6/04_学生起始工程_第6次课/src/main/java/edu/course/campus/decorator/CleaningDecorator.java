package edu.course.campus.decorator;

/** 在内部场地服务成功完成后安排清洁。 */
public class CleaningDecorator extends VenueDecorator {
    public CleaningDecorator(VenueService inner) {
        super(inner);
    }

    public int cost() {
        return inner.cost() + 3000;
    }

    public String description() {
        return inner.description() + "+清洁";
    }

    public void serve(String id) {
        inner.serve(id);
        System.out.println("【清洁】活动结束后清洁场地:" + id);
    }
}
