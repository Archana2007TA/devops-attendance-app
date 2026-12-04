import os
import sys
import json
import re

# Use os.popen to inspect live Docker container logs
log_output = os.popen("docker logs attendance-web 2>&1").read()

# Use regex (re) to extract all INFO and ERROR events
info_logs = re.findall(r"\[INFO\].*", log_output)
error_logs = re.findall(r"\[ERROR\].*", log_output)

report = {
    "script_executed_by": sys.argv[0],
    "total_saved_records_logged": len(info_logs),
    "total_validation_errors": len(error_logs),
    "latest_errors": error_logs[-3:]
}

print(json.dumps(report, indent=4))