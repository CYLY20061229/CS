package edu.course.activity;
import java.util.ArrayList;
import java.util.List;
public final class InMemoryApplicationRepository implements ApplicationRepository {
  private final List<ActivityApplication> applications = new ArrayList<>();
  public void save(ActivityApplication application) { applications.add(application); }
  public int count() { return applications.size(); }
}
