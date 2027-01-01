package edu.course.practice.template;

// 发送登记结果给社团负责人。教学实现只打印，不连接真实平台。
public interface NoticeSender {
    void send(String receiver, String message);
}
