package edu.course.creation;
public record Booking(String id, String resource) {
    public Booking {
        if(id==null || id.isBlank()) throw new IllegalArgumentException("ID_REQUIRED");
        if(resource==null || resource.isBlank()) throw new IllegalArgumentException("RESOURCE_REQUIRED");
    }
}
