package edu.course.activity;

public record EventDeliveryFailure(String eventId, String observerName, String reason) {
}
