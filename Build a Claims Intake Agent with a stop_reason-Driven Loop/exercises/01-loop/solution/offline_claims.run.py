import json
from pathlib import Path

from claims_intake.budget import Budget
from claims_intake.loop import run
from claims_intake.tracer import Tracer

from tests.fakes import (
    FakeBlock,
    FakeClient,
    FakeMessages,
    FakeResponse,
    FakeUsage,
)


def fake_tool_executor(name, inputs):
    return json.dumps({
        "ok": True,
        "tool": name,
        "inputs": inputs,
    })


def main():
    output_dir = Path("run_artifacts")
    output_dir.mkdir(exist_ok=True)

    trace_path = output_dir / "offline_claims_trace.jsonl"
    result_path = output_dir / "offline_claims_result.json"

    # Simulated Claude responses
    scripted = [
        FakeResponse(
            content=[
                FakeBlock(
                    type="tool_use",
                    id="tu_1",
                    name="lookup_policy",
                    input={"policy_id": "P1"},
                )
            ],
            stop_reason="tool_use",
            usage=FakeUsage(
                input_tokens=20,
                output_tokens=10,
            ),
        ),
        FakeResponse(
            content=[
                FakeBlock(
                    type="text",
                    text="Claims intake simulation completed.",
                )
            ],
            stop_reason="end_turn",
            usage=FakeUsage(
                input_tokens=30,
                output_tokens=5,
            ),
        ),
    ]

    client = FakeClient(
        messages=FakeMessages(scripted=scripted)
    )

    # Use the actual agent loop and file-based tracer
    with Tracer(trace_path) as tracer:
        state = run(
            client=client,
            model="fake-model",
            system="You are a claims intake assistant.",
            tools=[],
            messages=[
                {
                    "role": "user",
                    "content": "Process sample claim for policy P1.",
                }
            ],
            tool_executor=fake_tool_executor,
            budget=Budget(
    max_input_tokens=10000,
    max_wall_clock_s=120.0,
),
            tracer=tracer,
        )

    result = {
        "run_type": "offline_simulation",
        "model": "fake-model",
        "turn_count": state.turn_count,
        "total_input_tokens": state.total_input_tokens,
        "total_output_tokens": state.total_output_tokens,
        "final_content": [
            getattr(block, "text", str(block))
            for block in state.final_content
        ],
        "trace_file": str(trace_path),
    }

    result_path.write_text(
        json.dumps(result, indent=2),
        encoding="utf-8",
    )

    print("Offline Claims Intake Agent run completed!")
    print(f"Trace saved: {trace_path}")
    print(f"Result saved: {result_path}")


if __name__ == "__main__":
    main()