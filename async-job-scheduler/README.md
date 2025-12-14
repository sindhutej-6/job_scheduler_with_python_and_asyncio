# Async Job Scheduler (Python)

## Overview

This project is a simple command-line job scheduler built using Python’s asyncio library.
It reads job definitions from a YAML configuration file and executes them at fixed intervals while respecting job dependencies.

The scheduler demonstrates foundational concepts used in data orchestration tools like Airflow or Dagster, including asynchronous execution, dependency management, and structured logging.

## Requirements

- Python 3.8 or higher
- PyYAML

## Installation

1. Clone the repository:

git clone <your-github-repo-url>
cd async-job-scheduler

2. Install dependencies:

pip install -r requirements.txt

## Running the Scheduler

Run the scheduler using:

python scheduler.py

The scheduler runs continuously and checks every second for jobs that are due to run.

To stop the scheduler, press:

Ctrl + C

## jobs.yml Configuration Format

The scheduler reads job definitions from jobs.yml.

Basic structure:

jobs:
  - name: job_name
    command: "shell command to execute"
    interval: interval_in_seconds
    dependencies:
      - other_job_name

Field explanation:

- name (required): Unique name of the job
- command (required): Shell command to execute
- interval (required): Execution interval in seconds
- dependencies (optional): List of job names that must complete successfully before this job runs

## Example jobs.yml

jobs:
  - name: job_a
    command: "echo Job A running"
    interval: 5

  - name: job_b
    command: "echo Job B running"
    interval: 5
    dependencies:
      - job_a

  - name: job_c
    command: "exit 1"
    interval: 10

  - name: job_d
    command: "echo Job D running"
    interval: 10
    dependencies:
      - job_b
      - job_c

## Dependency Behavior

- A job will not run until all its dependencies have completed successfully.
- If a dependency fails, dependent jobs will wait and log a dependency waiting message.
- Jobs are executed concurrently using Python’s asyncio event loop.

## Logging Format

All scheduler output is printed to standard output in structured JSON format.

Sample log output:

{"timestamp":"2025-01-01T10:00:00","level":"INFO","event":"SCHEDULER_START","message":"Scheduler started"}
{"timestamp":"2025-01-01T10:00:05","level":"INFO","event":"JOB_START","job_name":"job_a","message":"Job started"}
{"timestamp":"2025-01-01T10:00:05","level":"INFO","event":"JOB_SUCCESS","job_name":"job_a","message":"Job A running"}
{"timestamp":"2025-01-01T10:00:10","level":"ERROR","event":"JOB_FAILURE","job_name":"job_c","message":"Job failed"}

## Notes

- All timestamps are logged in UTC.
- A non-zero exit code indicates job failure.
- This scheduler is intended for learning and demonstration purposes.
