package edu.course.creation;

@FunctionalInterface
public interface Checklist {
    boolean accepts(String proof);
}
