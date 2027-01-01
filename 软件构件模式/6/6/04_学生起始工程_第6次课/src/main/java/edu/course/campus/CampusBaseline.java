package edu.course.campus;

import edu.course.campus.adapter.LegacyCampusClient;

// 供行为对照的直接实现。完成任务时用模式组织对象，并验证相同业务结果。
public class CampusBaseline {
    public int venueCost(boolean guidance, boolean cleaning) {
        int total = 10000;
        if (guidance) { total = total + 2000; }
        if (cleaning) { total = total + 3000; }
        return total;
    }
    public int equipmentTotal() { return 8000 + 2000 + 3000; }
    public String notify(String type, String channel, String id, String userId) {
        String text;
        if ("REGISTERED".equals(type)) { text = "活动筹备已登记:" + id; }
        else { text = "活动地点变更:" + id; }
        if ("EMAIL".equals(channel)) { return "EMAIL:" + text; }
        LegacyCampusClient client = new LegacyCampusClient();
        return client.pushTo(userId, text);
    }
    // 直接实现的行为对照，登记入口不调用实际场地执行。
    public void serve(String id, boolean guidance, boolean cleaning) {
        if (guidance) System.out.println("【引导】安排现场引导:" + id);
        System.out.println("执行场地服务:" + id);
        if (cleaning) System.out.println("【清洁】活动结束后清洁场地:" + id);
    }
}
