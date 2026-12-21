# Run a saved Studio workflow

Use the kit README to create a clean project with the wheel and npm archive installed. Serve demo only on 127.0.0.1 port 8765. Open the demo in a normal Bowl tab. Import reviewed-records.json, inspect each step in the visual editor, validate and save. Use `workflow list` in Bowl Console to copy its saved ID. In the System Terminal, from the project directory, run these commands one client at a time.

```bash
read -rp 'Socket path ' socket
read -rp 'Instance ID ' instance
read -rp 'Saved ID ' workflow
.venv/bin/python program.py "$socket" "$instance" "$workflow"
node program.mjs "$socket" "$instance" "$workflow"
./node_modules/.bin/tsc --target ES2022 --module NodeNext --moduleResolution NodeNext --strict --skipLibCheck studio.mts
node studio.mjs "$socket" "$instance" "$workflow"
```

Use the TypeScript development dependencies listed in the kit. For each run reload the form, issue a fresh code and enter it at the hidden prompt. Review the requested grants, saved plan and four writes. Check the two rows and the JSON report named python-program, node-program or typescript-program with extension .json. The SDK extracts a table separately after the run. Stop via Operations. If interrupted, inspect committed effects before another attempt.

| Python Browser | JavaScript Browser | Purpose |
| --- | --- | --- |
| workflow_support | workflowSupport | Negotiate workflow v2 on protocol v1 |
| validate_workflow | validateWorkflow | Check saved ID on the authorized origin |
| run_workflow | runWorkflow | Validate, request review and obtain an operation |
| workflow_status | workflowStatus | Inspect the operation |
| pause_workflow | pauseWorkflow | Request a checkpoint |
| resume_workflow | resumeWorkflow | Resume with current authorization |

Pass the operation to status and control methods. Cancel through the operation or Node AbortSignal. Handle structured errors and disconnect in cleanup. The browser owns lookup, editing and review. No client can list unrelated plans. SDK execution is limited to 12 operations with no runtime parameters, temporary references, navigation, read step or data.read capability in the plan. Use the interactive Studio for those supported browser-only actions. Do not serialize grants or enter a code in a command.
