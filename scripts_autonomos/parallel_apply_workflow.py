"""
Dynamic run_workflow template for parallel multi-URL job application execution.
Invoke via run_workflow(ScriptPath="D:/agentes/scripts_autonomos/parallel_apply_workflow.py", Args={"urls": [...]})
"""

urls = args.get("urls", [])
if not urls:
    log("No URLs provided in Args['urls'].")
    result = []
else:
    phase("Parallel Job Application Execution")
    schema = {
        "type": "object",
        "properties": {
            "url": {"type": "string"},
            "platform": {"type": "string"},
            "role": {"type": "string"},
            "status": {
                "type": "string",
                "enum": [
                    "SUBMITTED",
                    "AI_INTERVIEW_PENDING",
                    "AWAITING_MANUAL_UPLOAD",
                    "CLOSED",
                    "REJECTED_CLT_ONSITE",
                    "BLOCKED"
                ]
            },
            "interview_url": {"type": "string"},
            "notes": {"type": "string"}
        },
        "required": ["url", "role", "status"]
    }

    async def apply_one(url):
        prompt = (
            f"Open {url} in a dedicated tab.\n"
            "1. Read D:\\agentes\\sub_agentes\\qa_bank.json if needed, and verify the role is NOT CLT full-time or onsite/hybrid.\n"
            "2. Never mention WEEDVERSO (use ELT - Finance Advisor).\n"
            "3. Fill all form fields in ONE batched DOM script using React-safe nativeInputValueSetter + input/change events.\n"
            "4. Submit up to confirmation/formResponse or stop cleanly at live mic/video AI interview or upload permission block.\n"
            "5. Call finish with structured JSON result."
        )
        return await agent(
            prompt=prompt,
            schema=schema,
            role=f"Applicant: {url[:45]}",
            type_name="browser",
            model="flash"
        )

    results = await parallel(urls, apply_one)
    for r in results:
        log(r["status"], "|", r["role"], "|", r["url"])
    result = results
