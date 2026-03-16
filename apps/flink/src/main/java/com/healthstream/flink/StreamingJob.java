package com.healthstream.flink;

import com.healthstream.flink.functions.LlmAsyncFunction;
import com.healthstream.flink.sinks.ClickHouseSink;
import java.time.Duration;
import java.util.concurrent.TimeUnit;
import org.apache.flink.api.common.eventtime.WatermarkStrategy;
import org.apache.flink.api.common.restartstrategy.RestartStrategies;
import org.apache.flink.api.common.serialization.SimpleStringSchema;
import org.apache.flink.connector.kafka.source.KafkaSource;
import org.apache.flink.connector.kafka.source.enumerator.initializer.OffsetsInitializer;
import org.apache.flink.streaming.api.CheckpointingMode;
import org.apache.flink.streaming.api.datastream.AsyncDataStream;
import org.apache.flink.streaming.api.datastream.DataStream;
import org.apache.flink.streaming.api.environment.StreamExecutionEnvironment;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Base job Jour 8.
 * Lit mimic-vitals depuis Kafka et prépare le pipeline pour enrichissement/sink.
 */
public class StreamingJob {
  private static final Logger LOG = LoggerFactory.getLogger(StreamingJob.class);
  private static final int JOB_PARALLELISM = 2;
  private static final long ASYNC_TIMEOUT_SECONDS = 2L;
  private static final int ASYNC_CAPACITY = 300;
  private static final int CLICKHOUSE_BATCH_SIZE = 750;

  public static void main(String[] args) throws Exception {
    StreamExecutionEnvironment env = StreamExecutionEnvironment.getExecutionEnvironment();

    // Exactly-once baseline attendu pour Jour 8.
    env.enableCheckpointing(10_000L, CheckpointingMode.EXACTLY_ONCE);
    env.getCheckpointConfig().setCheckpointTimeout(60_000L);
    env.getCheckpointConfig().setMinPauseBetweenCheckpoints(5_000L);
    env.getCheckpointConfig().setMaxConcurrentCheckpoints(1);
    env.getCheckpointConfig().setTolerableCheckpointFailureNumber(3);

    env.setRestartStrategy(
        RestartStrategies.fixedDelayRestart(5, org.apache.flink.api.common.time.Time.seconds(5)));
    env.setParallelism(JOB_PARALLELISM);

    KafkaSource<String> kafkaSource =
        KafkaSource.<String>builder()
            .setBootstrapServers("icu-kafka-kafka-bootstrap.data.svc:9092")
            .setTopics("mimic-vitals")
            .setGroupId("flink-vitals-consumer")
            .setStartingOffsets(OffsetsInitializer.latest())
            .setValueOnlyDeserializer(new SimpleStringSchema())
            .build();

    DataStream<String> source =
        env.fromSource(kafkaSource, WatermarkStrategy.noWatermarks(), "kafka-source")
            .assignTimestampsAndWatermarks(
                WatermarkStrategy.<String>forBoundedOutOfOrderness(Duration.ofSeconds(5))
                    .withIdleness(Duration.ofSeconds(30)));

    DataStream<String> enriched =
        AsyncDataStream.unorderedWait(
                source,
                new LlmAsyncFunction(),
                ASYNC_TIMEOUT_SECONDS,
                TimeUnit.SECONDS,
                ASYNC_CAPACITY)
            .name("llm-async-enrichment");

    enriched.print().name("stdout-enriched-debug");

    enriched
        .addSink(
            new ClickHouseSink(
                "jdbc:clickhouse://clickhouse.monitoring.svc.cluster.local:8123/default",
                "vitals_metrics",
                CLICKHOUSE_BATCH_SIZE))
        .name("clickhouse-sink-batch");

    LOG.info(
        "Starting Flink job healthstream-icu-streaming (parallelism={}, asyncCapacity={}, clickhouseBatch={})",
        JOB_PARALLELISM,
        ASYNC_CAPACITY,
        CLICKHOUSE_BATCH_SIZE);
    env.execute("healthstream-icu-streaming");
  }
}
