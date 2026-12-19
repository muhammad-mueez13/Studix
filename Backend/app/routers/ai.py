from fastapi import APIRouter, Depends, HTTPException
from app.deps import get_current_user
from app.models import User
from app.schemas import MentorIn, QuizIn, VisualizeIn, PlannerIn
from app.services.gemini import generate_text, extract_json

router = APIRouter(prefix="/api/ai", tags=["Studix AI"])

@router.post("/mentor")
async def mentor(payload: MentorIn, user: User = Depends(get_current_user)):
    history = payload.history[-10:]
    history_text = "\n".join(
        f"{'Student' if item.get('role') == 'user' else 'Studix AI'}: {str(item.get('content',''))[:2500]}"
        for item in history if item.get("role") in ("user", "model") and isinstance(item.get("content", ""), str)
    )
    prompt = f"""You are Studix AI Mentor, a supportive, accurate tutor for a general-purpose study app.
Student profile: education={user.education}; fields={user.field}; subjects={', '.join(user.subjects or [])}.
Explain clearly at an appropriate level. Use structured steps, examples, and check understanding. Do not claim certainty if unsure.
Conversation:
{history_text}
Student's latest question: {payload.message}
Respond in helpful plain text/Markdown. Do not invent citations or claim to have accessed private resources."""
    answer = await generate_text(prompt, 0.45)
    return {"answer": answer.strip()}

@router.post("/quiz")
async def quiz(payload: QuizIn, user: User = Depends(get_current_user)):
    prompt = f"""Create {payload.count} original multiple-choice study questions about: {payload.topic}.
Student education: {user.education}. Level: {payload.level}.
Return ONLY valid JSON in this exact shape:
{{"questions":[{{"question":"...","options":["A","B","C","D"],"answer_index":0,"explanation":"..."}}, ...]}}
Rules: exactly {payload.count} questions; exactly 4 options each; answer_index is integer 0-3; one unambiguously correct answer; explanations concise; do not include markdown fences."""
    data = extract_json(await generate_text(prompt, 0.35))
    questions = data.get("questions") if isinstance(data, dict) else None
    if not isinstance(questions, list) or len(questions) < 3:
        raise HTTPException(status_code=502, detail="AI did not generate enough valid questions.")
    cleaned = []
    for q in questions[:payload.count]:
        if not isinstance(q, dict): continue
        opts = q.get("options")
        idx = q.get("answer_index")
        if not isinstance(q.get("question"), str) or not isinstance(opts, list) or len(opts) != 4 or not isinstance(idx, int) or idx not in range(4):
            continue
        cleaned.append({"question": q["question"], "options": [str(x) for x in opts], "answer_index": idx, "explanation": str(q.get("explanation", ""))})
    if len(cleaned) < 3:
        raise HTTPException(status_code=502, detail="AI returned malformed quiz questions. Please retry.")
    return {"questions": cleaned}

@router.post("/visualize")
async def visualize(payload: VisualizeIn, user: User = Depends(get_current_user)):
    prompt = f"""Create a beginner-friendly concept map for topic: {payload.topic}.
Student fields: {user.field}; subjects: {', '.join(user.subjects or [])}; level: {payload.level}.
Return ONLY JSON:
{{"title":"...","summary":"...","nodes":[{{"id":"n1","label":"..."}},{{"id":"n2","label":"..."}}],"edges":[{{"from":"n1","to":"n2","label":"relates to"}}]}}
Rules: 5 to 9 nodes, short labels, IDs unique, edge endpoints must exist, 4 to 12 edges. Avoid unsupported facts. No markdown fences."""
    data = extract_json(await generate_text(prompt, 0.35))
    nodes = data.get("nodes", []) if isinstance(data, dict) else []
    edges = data.get("edges", []) if isinstance(data, dict) else []
    if not isinstance(nodes, list) or not isinstance(edges, list) or not nodes:
        raise HTTPException(status_code=502, detail="AI returned an invalid concept map.")
    ids = {n.get("id") for n in nodes if isinstance(n, dict) and isinstance(n.get("id"), str)}
    safe_nodes = [{"id": n["id"], "label": str(n.get("label", ""))[:80]} for n in nodes if isinstance(n, dict) and n.get("id") in ids and n.get("label")]
    safe_edges = [{"from": e["from"], "to": e["to"], "label": str(e.get("label", "relates to"))[:50]} for e in edges if isinstance(e, dict) and e.get("from") in ids and e.get("to") in ids]
    if not safe_nodes:
        raise HTTPException(status_code=502, detail="AI returned no usable concept nodes.")
    return {"title": str(data.get("title", payload.topic)), "summary": str(data.get("summary", "")), "nodes": safe_nodes[:12], "edges": safe_edges[:20]}

@router.post("/planner")
async def planner(payload: PlannerIn, user: User = Depends(get_current_user)):
    prompt = f"""Build a realistic weekly study plan.
Subjects: {payload.subjects}
Study days (Monday=0 through Sunday=6): {payload.days}
Maximum target per day: {payload.hours_per_day} hours.
Give extra attention to weak subjects: {payload.weak_subjects}.
Return ONLY JSON:
{{"sessions":[{{"day_index":0,"subject":"...","title":"Specific topic or task","duration_minutes":45}}]}}
Rules: schedule only selected days; each day total must not exceed {int(payload.hours_per_day*60)} minutes; duration 20-120 minutes; subject must be from the supplied list; include 1-4 sessions per selected day; sessions should be actionable. No markdown fences."""
    data = extract_json(await generate_text(prompt, 0.35))
    sessions = data.get("sessions") if isinstance(data, dict) else None
    if not isinstance(sessions, list):
        raise HTTPException(status_code=502, detail="AI returned an invalid study plan.")
    allowed = set(payload.subjects); day_totals = {}; cleaned = []
    for s in sessions:
        if not isinstance(s, dict): continue
        try:
            day, minutes = int(s["day_index"]), int(s["duration_minutes"])
            subject, title = str(s["subject"]), str(s["title"]).strip()
        except (KeyError, TypeError, ValueError):
            continue
        if day not in payload.days or subject not in allowed or not 20 <= minutes <= 120 or not title: continue
        if day_totals.get(day, 0) + minutes > int(payload.hours_per_day*60): continue
        day_totals[day] = day_totals.get(day, 0) + minutes
        cleaned.append({"day_index": day, "subject": subject, "title": title[:160], "duration_minutes": minutes})
    if not cleaned:
        raise HTTPException(status_code=502, detail="AI could not create a valid plan. Try fewer subjects or more study time.")
    return {"sessions": cleaned}
