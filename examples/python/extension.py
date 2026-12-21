"""Write one portable button counter to stdout."""

import sys
from bowl_sdk.extensions import create_extension, operation, portable

sys.stdout.buffer.write(
    portable(create_extension("local.demo", [operation("roleCount", role="button")]))
)
