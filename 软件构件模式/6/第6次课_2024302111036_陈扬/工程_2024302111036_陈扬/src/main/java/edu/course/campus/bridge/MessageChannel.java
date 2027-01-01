package edu.course.campus.bridge;

// 实现部分：接收已经形成的正文，返回模拟发送结果。
public interface MessageChannel {
    String send(String text);
}
