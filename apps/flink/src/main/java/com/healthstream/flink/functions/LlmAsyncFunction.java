package com.healthstream.flink.functions;

import com.healthstream.flink.utils.Resilience;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.Collections;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import org.apache.flink.configuration.Configuration;
import org.apache.flink.streaming.api.functions.async.ResultFuture;
import org.apache.flink.streaming.api.functions.async.RichAsyncFunction;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Enrichissement asynchrone via LLM local (Ollama).
 * Timeout court + circuit breaker pour éviter de bloquer le pipeline.
 */
public class LlmAsyncFunction extends RichAsyncFunction<String, String> {
  private static final Logger LOG = LoggerFactory.getLogger(LlmAsyncFunction.class);

  private final String ollamaUrl;
  private final long timeoutMs;
  private transient ExecutorService executor;
  private transient HttpClient httpClient;
  private transient Resilience resilience;

  public LlmAsyncFunction() {
    this("http://ollama.ai-ml.svc.cluster.local:11434/api/generate", 1200L);
  }

  public LlmAsyncFunction(String ollamaUrl, long timeoutMs) {
    this.ollamaUrl = ollamaUrl;
    this.timeoutMs = timeoutMs;
  }

  @Override
  public void open(Configuration parameters) {
    this.executor = Executors.newFixedThreadPool(8);
    this.httpClient = HttpClient.newBuilder().connectTimeout(Duration.ofMillis(500)).build();
    this.resilience = new Resilience(5, 15_000L);
    LOG.info("LlmAsyncFunction initialized with timeout {} ms", timeoutMs);
  }

  @Override
  public void close() {
    if (executor != null) {
      executor.shutdown();
      try {
        executor.awaitTermination(2, TimeUnit.SECONDS);
      } catch (InterruptedException ignored) {
        Thread.currentThread().interrupt();
      }
    }
  }

  @Override
  public void asyncInvoke(String input, ResultFuture<String> resultFuture) {
    if (!resilience.allowRequest()) {
      resultFuture.complete(Collections.singletonList(withFallback(input, "circuit_open")));
      return;
    }

    CompletableFuture
        .supplyAsync(() -> callLlm(input), executor)
        .orTimeout(timeoutMs, TimeUnit.MILLISECONDS)
        .whenComplete(
            (enriched, ex) -> {
              if (ex != null) {
                resilience.onFailure();
                resultFuture.complete(Collections.singletonList(withFallback(input, "timeout_or_error")));
              } else {
                resilience.onSuccess();
                resultFuture.complete(Collections.singletonList(enriched));
              }
            });
  }

  @Override
  public void timeout(String input, ResultFuture<String> resultFuture) {
    resilience.onFailure();
    resultFuture.complete(Collections.singletonList(withFallback(input, "async_timeout")));
  }

  private String callLlm(String input) {
    String prompt = "Summarize clinical risk in one short sentence for: " + input;
    String body =
        "{"
            + "\"model\":\"mistral\","
            + "\"prompt\":"
            + toJson(prompt)
            + ","
            + "\"stream\":false"
            + "}";

    HttpRequest request =
        HttpRequest.newBuilder(URI.create(ollamaUrl))
            .timeout(Duration.ofMillis(timeoutMs))
            .header("Content-Type", "application/json")
            .POST(HttpRequest.BodyPublishers.ofString(body))
            .build();

    try {
      HttpResponse<String> response =
          httpClient.send(request, HttpResponse.BodyHandlers.ofString());
      if (response.statusCode() >= 200 && response.statusCode() < 300) {
        return input + " | llm_status=ok";
      }
      resilience.onFailure();
      return withFallback(input, "llm_http_" + response.statusCode());
    } catch (IOException | InterruptedException e) {
      if (e instanceof InterruptedException) {
        Thread.currentThread().interrupt();
      }
      resilience.onFailure();
      return withFallback(input, "llm_unreachable");
    }
  }

  private static String withFallback(String input, String reason) {
    return input + " | llm_status=fallback | reason=" + reason;
  }

  private static String toJson(String raw) {
    return "\"" + raw.replace("\\", "\\\\").replace("\"", "\\\"") + "\"";
  }
}
