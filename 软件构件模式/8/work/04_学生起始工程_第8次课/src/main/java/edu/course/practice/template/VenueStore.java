package edu.course.practice.template;

import org.springframework.stereotype.Component;
import java.util.ArrayList;
import java.util.List;

@Component
// 一个对象保存本次运行中的登记记录，程序退出后不保留。
public class VenueStore {
    private final List<String> records = new ArrayList<String>();
    public void save(String record) { records.add(record); }
    public int count() { return records.size(); }
}
