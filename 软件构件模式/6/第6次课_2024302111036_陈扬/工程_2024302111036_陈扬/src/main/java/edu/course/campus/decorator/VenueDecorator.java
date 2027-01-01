package edu.course.campus.decorator;

/** 保存被包装对象的装饰基类。 */
public abstract class VenueDecorator implements VenueService {
    protected final VenueService inner;

    protected VenueDecorator(VenueService inner) {
        this.inner = inner;
    }
}
