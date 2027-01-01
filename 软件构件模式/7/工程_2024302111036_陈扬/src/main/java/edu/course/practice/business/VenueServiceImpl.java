package edu.course.practice.business;

import java.util.ArrayList;
import java.util.List;
// 场地业务的真实实现。代理增强发生在外部，本类只负责登记。
public class VenueServiceImpl implements VenueService {
    // 内存中的登记记录；每个对象各自维护自己的列表。
    private List<String> records = new ArrayList<String>();
    // 保存一次登记并生成回执，不检查场地冲突。
    public String reserve(String activityId, String roomName) {
        records.add(activityId + ":" + roomName);
        return "场地已登记:" + activityId + ":" + roomName;
    }
    // 可核对业务执行次数；接口没有声明它，接口代理不能直接调用它。
    public int getRecordCount() { return records.size(); }
}
