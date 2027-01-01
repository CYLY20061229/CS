package edu.course.practice.manual;

public class EmailNoticeSender implements NoticeSender {
    public void send(String receiver, String message) {
        System.out.println("邮件模拟:" + receiver + ":" + message);
    }
}
