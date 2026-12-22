from app.agents import deterministic_plan

def test_plan_returns_steps_and_test_plan():
    files = [{"path":"app/auth.py","text":"def authenticate_user(token): return True","symbols":["authenticate_user"]}]
    plan = deterministic_plan("Fix token authentication in authenticate_user", files)
    assert plan["implementation_steps"]
    assert plan["test_plan"]
    assert plan["relevant_files"][0]["path"] == "app/auth.py"
