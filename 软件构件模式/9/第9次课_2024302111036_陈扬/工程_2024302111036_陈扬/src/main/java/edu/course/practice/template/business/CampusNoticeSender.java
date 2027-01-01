package edu.course.practice.template.business;

import org.springframework.stereotype.Component;
@Component
public class CampusNoticeSender implements NoticeSender {
    public void send(String receiver, String message) {
        System.out.println("站内信:" + receiver + ":" + message);
    }
}
