import asyncio
import yaml
import json
import time
from datetime import datetime


def log_event(level, event, message, job_name=None):
    log_entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "level": level,
        "event": event,
        "message": message
    }

    if job_name:
        log_entry["job_name"] = job_name

    print(json.dumps(log_entry))


def load_jobs(config_file="jobs.yml"):
    try:
        with open(config_file, "r") as file:
            config = yaml.safe_load(file)
    except FileNotFoundError:
        log_event(
            level="ERROR",
            event="CONFIG_ERROR",
            message=f"{config_file} not found"
        )
        raise
    except yaml.YAMLError as e:
        log_event(
            level="ERROR",
            event="CONFIG_ERROR",
            message=f"Invalid YAML format: {str(e)}"
        )
        raise

    if not config or "jobs" not in config:
        log_event(
            level="ERROR",
            event="CONFIG_ERROR",
            message="Missing 'jobs' section in config"
        )
        raise ValueError("Invalid config file")

    jobs = {}

    for job in config["jobs"]:
        if "name" not in job or "command" not in job or "interval" not in job:
            log_event(
                level="ERROR",
                event="CONFIG_ERROR",
                message="Job missing required fields"
            )
            raise ValueError("Invalid job definition")

        jobs[job["name"]] = {
            "command": job["command"],
            "interval": job["interval"],
            "dependencies": job.get("dependencies", [])
        }

    return jobs


async def run_job(job_name, job_config):
    command = job_config["command"]

    log_event(
        level="INFO",
        event="JOB_START",
        message="Job started",
        job_name=job_name
    )

    try:
        process = await asyncio.create_subprocess_shell(
            command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        stdout, stderr = await process.communicate()
        exit_code = process.returncode

        if exit_code == 0:
            log_event(
                level="INFO",
                event="JOB_SUCCESS",
                message=stdout.decode().strip() or "Job completed successfully",
                job_name=job_name
            )
            return True
        else:
            log_event(
                level="ERROR",
                event="JOB_FAILURE",
                message=stderr.decode().strip() or "Job failed",
                job_name=job_name
            )
            return False

    except Exception as e:
        log_event(
            level="ERROR",
            event="JOB_ERROR",
            message=str(e),
            job_name=job_name
        )
        return False


async def scheduler_loop(jobs):
    last_run = {}
    completed = {}
    running_tasks = {}

    while True:
        current_time = time.time()

        for job_name, job_config in jobs.items():
            interval = job_config["interval"]
            dependencies = job_config["dependencies"]

            # Skip if already running
            if job_name in running_tasks:
                continue

            # Check interval
            last_run_time = last_run.get(job_name, 0)
            if current_time - last_run_time < interval:
                continue

            # Check dependencies
            deps_satisfied = True
            for dep in dependencies:
                if not completed.get(dep, False):
                    deps_satisfied = False
                    log_event(
                        level="INFO",
                        event="JOB_WAITING",
                        message=f"Waiting for dependency: {dep}",
                        job_name=job_name
                    )
                    break

            if not deps_satisfied:
                continue

            async def job_wrapper(name, config):
                success = await run_job(name, config)
                completed[name] = success
                last_run[name] = time.time()
                running_tasks.pop(name, None)

            task = asyncio.create_task(job_wrapper(job_name, job_config))
            running_tasks[job_name] = task

        await asyncio.sleep(1)


async def main():
    try:
        jobs = load_jobs()
    except Exception:
        return

    log_event(
        level="INFO",
        event="SCHEDULER_START",
        message="Scheduler started"
    )

    await scheduler_loop(jobs)


if __name__ == "__main__":
    asyncio.run(main())
