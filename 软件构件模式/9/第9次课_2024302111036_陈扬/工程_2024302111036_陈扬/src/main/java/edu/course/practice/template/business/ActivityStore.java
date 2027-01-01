package edu.course.practice.template.business;

import org.springframework.stereotype.Component;
import java.util.ArrayList;
import java.util.List;
@Component
public class ActivityStore {
    private final List<String> records = new ArrayList<String>();
    public void save(String record) { records.add(record); }
    public int count() { return records.size(); }
}
