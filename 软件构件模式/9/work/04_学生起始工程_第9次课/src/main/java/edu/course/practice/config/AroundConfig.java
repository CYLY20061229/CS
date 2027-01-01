package edu.course.practice.config;

import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.ComponentScan;
import org.springframework.context.annotation.EnableAspectJAutoProxy;
@Configuration
@ComponentScan({"edu.course.practice.business", "edu.course.practice.around"})
@EnableAspectJAutoProxy(proxyTargetClass = false)
public class AroundConfig { }
