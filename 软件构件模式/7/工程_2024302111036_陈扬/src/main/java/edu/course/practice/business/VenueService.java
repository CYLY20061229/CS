package edu.course.practice.business;

// 场地办理接口：规定输入和返回值；登记不代表审批。
public interface VenueService {
    // 把活动编号与场地名称关联，并返回登记回执。
    String reserve(String activityId, String roomName);
}
