package edu.course.campus.decorator;

// 组件接口：基础服务和包装后的服务使用相同方法。
public interface VenueService {
    int cost();
    String description();
    void serve(String id);
}
