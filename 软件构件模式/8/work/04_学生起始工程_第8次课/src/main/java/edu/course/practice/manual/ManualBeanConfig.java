package edu.course.practice.manual;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

// 选做：显式注册普通Java类，不扫描task包。
@Configuration
public class ManualBeanConfig {
    @Bean
    public VenueStore venueStore() {
        return new VenueStore();
    }

    @Bean
    public NoticeSender noticeSender() {
        return new EmailNoticeSender();
    }

    @Bean
    public VenueService venueService(VenueStore store, NoticeSender sender) {
        return new VenueService(store, sender);
    }
}
