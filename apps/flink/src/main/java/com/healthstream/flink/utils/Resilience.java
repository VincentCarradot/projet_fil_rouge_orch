package com.healthstream.flink.utils;

import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Circuit breaker minimal pour les appels externes (LLM).
 */
public class Resilience {
  private final int failureThreshold;
  private final long openMs;
  private final AtomicInteger consecutiveFailures = new AtomicInteger(0);
  private final AtomicLong openedAtEpochMs = new AtomicLong(0L);

  public Resilience(int failureThreshold, long openMs) {
    this.failureThreshold = failureThreshold;
    this.openMs = openMs;
  }

  public boolean allowRequest() {
    long openedAt = openedAtEpochMs.get();
    if (openedAt == 0L) {
      return true;
    }
    long now = System.currentTimeMillis();
    if (now - openedAt >= openMs) {
      // Half-open simplifié: on autorise un nouvel essai.
      openedAtEpochMs.compareAndSet(openedAt, 0L);
      return true;
    }
    return false;
  }

  public void onSuccess() {
    consecutiveFailures.set(0);
    openedAtEpochMs.set(0L);
  }

  public void onFailure() {
    int failures = consecutiveFailures.incrementAndGet();
    if (failures >= failureThreshold) {
      openedAtEpochMs.compareAndSet(0L, System.currentTimeMillis());
    }
  }
}
