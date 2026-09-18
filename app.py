from fastapi import FastAPI, HTTPException
from schemas import ScenarioRequest, OptimizeResponse

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/optimize-energy", response_model=OptimizeResponse)
def optimize_energy(req: ScenarioRequest):
    try:
        from interpreter import interpret_notes
        from guardrails import validate_directives
        from optimizer import solve

        # Pass battery capacity so % reserve can be converted to kWh
        raw = interpret_notes(req.operator_notes, req.battery.capacity_kwh)
        directives = validate_directives(raw, req.operator_notes)
        plan = solve(req, directives)
        return plan
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"{type(e).__name__}: {e}")
