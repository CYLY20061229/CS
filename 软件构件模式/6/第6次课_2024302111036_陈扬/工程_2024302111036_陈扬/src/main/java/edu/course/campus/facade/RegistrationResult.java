package edu.course.campus.facade;

public class RegistrationResult {
    private Registration record;
    private String message;
    public RegistrationResult(Registration record, String message) {
        this.record = record;
        this.message = message;
    }
    public Registration getRecord() { return record; }
    public String getMessage() { return message; }
}
