package edu.course.practice.template;

import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.ComponentScan;
import org.springframework.context.annotation.EnableAspectJAutoProxy;
@Configuration
@ComponentScan({"edu.course.practice.template.business", "edu.course.practice.template.aspect"})
@EnableAspectJAutoProxy(proxyTargetClass = false)
public class TemplateConfig { }
