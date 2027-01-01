package edu.course.practice.business;

import java.util.ArrayList;
import java.util.List;
public class VenueServiceImpl implements VenueService {
    private List<String> records = new ArrayList<String>();
    public String reserve(String activityId, String roomName) {
        records.add(activityId + ":" + roomName);
        return "场地已登记:" + activityId + ":" + roomName;
    }
    // 可用于核对真实对象的登记次数，不属于代理接口。
    public int getRecordCount() { return records.size(); }
}
