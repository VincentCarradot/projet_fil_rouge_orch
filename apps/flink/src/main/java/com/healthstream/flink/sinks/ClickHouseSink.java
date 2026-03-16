package com.healthstream.flink.sinks;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.sql.Timestamp;
import org.apache.flink.configuration.Configuration;
import org.apache.flink.streaming.api.functions.sink.RichSinkFunction;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Sink ClickHouse en batch (500-1000 records recommandé Jour 8).
 */
public class ClickHouseSink extends RichSinkFunction<String> {
  private static final Logger LOG = LoggerFactory.getLogger(ClickHouseSink.class);
  private static final ObjectMapper MAPPER = new ObjectMapper();

  private final String jdbcUrl;
  private final String table;
  private final int batchSize;

  private transient Connection connection;
  private transient PreparedStatement statement;
  private transient int pending;

  public ClickHouseSink(String jdbcUrl, String table, int batchSize) {
    this.jdbcUrl = jdbcUrl;
    this.table = table;
    this.batchSize = batchSize;
  }

  @Override
  public void open(Configuration parameters) throws Exception {
    this.connection = DriverManager.getConnection(jdbcUrl);
    this.connection.setAutoCommit(false);
    String sql =
        "INSERT INTO "
            + table
            + " (event_time, patient_id, vital_type, value, unit, llm_status, raw_payload) "
            + "VALUES (?, ?, ?, ?, ?, ?, ?)";
    this.statement = connection.prepareStatement(sql);
    this.pending = 0;
    LOG.info("ClickHouseSink initialized with batchSize={}", batchSize);
  }

  @Override
  public void invoke(String value, Context context) throws Exception {
    ParsedEvent evt = parse(value);

    statement.setTimestamp(1, new Timestamp(evt.eventTimeMs));
    statement.setString(2, evt.patientId);
    statement.setString(3, evt.vitalType);
    statement.setDouble(4, evt.metricValue);
    statement.setString(5, evt.unit);
    statement.setString(6, evt.llmStatus);
    statement.setString(7, value);
    statement.addBatch();
    pending++;

    if (pending >= batchSize) {
      flushBatch();
    }
  }

  @Override
  public void close() throws Exception {
    if (pending > 0) {
      flushBatch();
    }
    if (statement != null) {
      statement.close();
    }
    if (connection != null) {
      connection.close();
    }
  }

  private void flushBatch() throws SQLException {
    statement.executeBatch();
    connection.commit();
    LOG.info("Inserted {} records into ClickHouse", pending);
    pending = 0;
  }

  private ParsedEvent parse(String payload) {
    String[] parts = payload.split("\\|", 3);
    String jsonPart = parts[0].trim();
    String llmStatus = "unknown";
    if (payload.contains("llm_status=ok")) {
      llmStatus = "ok";
    } else if (payload.contains("llm_status=fallback")) {
      llmStatus = "fallback";
    }

    try {
      JsonNode node = MAPPER.readTree(jsonPart);
      long eventTime = node.path("event_time").asLong(System.currentTimeMillis());
      String patientId = node.path("patient_id").asText("unknown");
      String vitalType = node.path("vital_type").asText("UNKNOWN");
      double metricValue = node.path("value").asDouble(0.0d);
      String unit = node.path("unit").isNull() ? null : node.path("unit").asText(null);
      return new ParsedEvent(eventTime, patientId, vitalType, metricValue, unit, llmStatus);
    } catch (Exception ex) {
      // Fallback strict pour éviter de perdre la ligne.
      return new ParsedEvent(
          System.currentTimeMillis(), "unknown", "UNKNOWN", 0.0d, null, "parse_error");
    }
  }

  private static class ParsedEvent {
    final long eventTimeMs;
    final String patientId;
    final String vitalType;
    final double metricValue;
    final String unit;
    final String llmStatus;

    ParsedEvent(
        long eventTimeMs,
        String patientId,
        String vitalType,
        double metricValue,
        String unit,
        String llmStatus) {
      this.eventTimeMs = eventTimeMs;
      this.patientId = patientId;
      this.vitalType = vitalType;
      this.metricValue = metricValue;
      this.unit = unit;
      this.llmStatus = llmStatus;
    }
  }
}
