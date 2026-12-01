# PipeGuard — technical brief

## Problem

Ice Stupa pipeline operations depend on water moving through a monitored system. When a flow interruption or unusual valve/flow relationship is observed, the available telemetry may be incomplete or irregular. That makes it harder to reconstruct the sequence of readings around an incident.

## Prototype approach

PipeGuard is a standalone software prototype that accepts a CSV export with timestamps, ambient temperature, water temperature, flow rate and logged valve state. It:

1. validates the input and reports missing, malformed, duplicated or irregular records;
2. calculates a transparent telemetry reliability screening index;
3. applies deterministic rules to flag selected flow/valve/temperature patterns;
4. reconstructs the surrounding time window and presents the evidence and diagnostic limitations; and
5. exports event and data-quality reports for review.

## What the demonstration shows

The bundled synthetic scenario contains three illustrative patterns: cold-context low flow while the valve is reported open, low flow without the cold-context trigger, and flow reported while the valve is reported closed. The app opens with this dataset by default, allowing a reviewer to explore the workflow without uploading a file.

## Limitations

The sample data is synthetic. Thresholds and broad plausibility bounds are illustrative, not calibrated to Ladakh or any particular installation. The reliability index is not a probability of sensor accuracy or a measure of physical system health. A low-flow pattern cannot, from these five fields alone, distinguish freezing from blockage, upstream supply loss, valve malfunction or sensor/logger error. PipeGuard does not control valves, make operational recommendations, or claim a confirmed root cause. It is not field-validated and is not affiliated with HIAL.

## What would be needed to adapt it responsibly

With permission from the operator, the next iteration would need:

- the actual sensor/channel list, names, units and sensor locations;
- the sampling interval, timestamp/time-zone conventions and known logger behaviour;
- clarification of whether valve state is a command or measured physical position;
- pressure or other relevant channels, if available;
- a small anonymised historical export covering normal operation and a few operator-reviewed incidents; and
- operator feedback on event definitions, thresholds and acceptable false-alarm rates.

The schema, parsing layer, thresholds and event rules could then be adapted and evaluated against the real system. No operational use should be claimed until this validation is completed.
