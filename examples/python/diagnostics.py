import json
import os
import stat
import sys

from bowl_sdk.diagnostics import summarize_report

with os.fdopen(
    os.open(sys.argv[1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb"
) as source:
    if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
        raise ValueError("Expected a regular local file")
    data = source.read(524289)
    if len(data) > 524288:
        raise ValueError("Report exceeds 512 KiB")
    print(
        json.dumps(
            summarize_report(json.loads(data.decode("utf8"))), separators=(",", ":")
        )
    )
