package edu.course.practice.task;

import org.springframework.stereotype.Component;

@Component("emailNotice")
public class EmailNoticeSender implements NoticeSender {
    public void send(String receiver, String message) {
        System.out.println("邮件模拟:" + receiver + ":" + message);
    }
}
