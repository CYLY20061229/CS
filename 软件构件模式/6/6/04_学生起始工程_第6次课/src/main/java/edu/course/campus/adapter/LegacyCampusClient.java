package edu.course.campus.adapter;

// 假设这是已经交付的旧组件。学生保留其方法签名。
// 本地返回字符串，模拟旧系统，不实际发送。
public class LegacyCampusClient {
    public String pushTo(String userId, String content) {
        return "LEGACY_CAMPUS[" + userId + "]:" + content;
    }
}
